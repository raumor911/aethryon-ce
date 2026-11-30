"""Pure local orchestration; no LLM, external action or hidden risk-to-money mapping."""
import copy
from datetime import datetime, timezone
from decimal import Decimal, Context, ROUND_HALF_EVEN, localcontext
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from .contracts import ROOT, contract, validate

VERSION = '0.1.0'
POLICY = 'AF-INTEROP-0.1.0'
CONTEXT = Context(prec=50, rounding=ROUND_HALF_EVEN)

def canonical(value):
    def check(v):
        if isinstance(v, float): raise ValueError('Binary floats forbidden; use decimal strings')
        if isinstance(v, dict):
            for x in v.values(): check(x)
        elif isinstance(v, list):
            for x in v: check(x)
    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)

def digest(value): return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()

def loads(text):
    def pairs(rows):
        obj = {}
        for k, v in rows:
            if k in obj: raise ValueError('Duplicate JSON key: ' + k)
            obj[k] = v
        return obj
    def reject(v): raise ValueError('Noninteger JSON numbers forbidden: ' + v)
    return json.loads(text, object_pairs_hook=pairs, parse_float=reject, parse_constant=reject)

def instant(text):
    result = datetime.fromisoformat(text.replace('Z', '+00:00'))
    if result.tzinfo is None: raise ValueError('Timestamp requires explicit timezone')
    return result

def unique(rows, key='id'):
    ids = [row[key] for row in rows]
    if len(ids) != len(set(ids)): raise ValueError('Duplicate ' + key)
    return {row[key]: row for row in rows}

def verify_install():
    lock = loads((ROOT / 'LOCK.json').read_text(encoding='utf-8'))
    for name, expected in lock['files'].items():
        p = ROOT / name
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            raise ValueError('Package integrity failed: ' + name)
    # A later added module must not silently become executable.
    actual = {str(p.relative_to(ROOT)) for folder in ('bridge', 'schemas', 'vendor')
              for p in (ROOT / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
    if actual != set(lock['files']): raise ValueError('Package inventory mismatch')
    return digest(lock)

def worker(engine, payload):
    proc = subprocess.run([sys.executable, '-I', str(ROOT / 'bridge' / 'worker.py')],
                          input=canonical({'engine': engine, 'payload': payload}),
                          text=True, capture_output=True, timeout=20, cwd=str(ROOT))
    if proc.returncode: raise ValueError('Engine process failed: ' + engine)
    result = loads(proc.stdout)
    if not result['ok']: raise ValueError(engine + ': ' + result['error'])
    return result['result']

def _execute(request):
    input_hash = digest(request)
    contract('interop-request.schema.json', request)
    lock_hash = verify_install()
    if (request['revision'] == 1) != (request['previous_result_sha256'] is None):
        raise ValueError('Revision 1 has no predecessor; later revisions require previous result hash')
    p = copy.deepcopy(request['forgaryon_project'])
    validate(p, loads((ROOT / 'vendor/forgaryon/project.schema.json').read_text(encoding='utf-8')),
             '$.forgaryon_project')
    job = request['aethryon_job']
    if job.get('evidence_cutoff') != request['evidence_cutoff']:
        raise ValueError('AETHRYON and bridge cutoffs differ')
    cutoff = instant(request['evidence_cutoff'])
    if p.get('schema_version') != '2.3.0' or p.get('purpose') != 'new_quote':
        raise ValueError('Bridge accepts FORGARYON 2.3.0 new_quote only; historical replay remains separate')
    if p.get('estimate_stage') not in ('preliminary', 'final_quote'):
        raise ValueError('Explicit native estimate_stage required')
    if p.get('project_id') != request['project_id']: raise ValueError('Project identifiers differ')
    c = p['commercial']
    if c.get('commercial_model') != 'standard_company' or c.get('profit_mode') != 'markup' or Decimal(c['profit_rate']) != Decimal('0.40'):
        raise ValueError('Bridge policy requires native CE 40% markup on complete cost')
    if p.get('commercial_policy_override'): raise ValueError('Policy overrides outside bridge 0.1.0 scope')
    if datetime.fromisoformat(p['date']).date() > cutoff.astimezone(timezone.utc).date():
        raise ValueError('Project date after cutoff')
    ae = unique(job['evidence'])
    timeline = unique(request['forgaryon_evidence_timeline'])
    native_evidence = unique(p['evidence'])
    if set(timeline) != set(native_evidence): raise ValueError('Every native evidence needs exactly one chronology record')
    chronology_pending = False
    for e in timeline.values():
        for k in ('fact_date', 'publication_date', 'available_at'):
            if e[k] is None: chronology_pending = True
            elif instant(e[k]) > cutoff: raise ValueError('FORGARYON evidence after cutoff: ' + e['id'])
    for price in p['prices']:
        if datetime.fromisoformat(price['date']).date() > cutoff.astimezone(timezone.utc).date():
            raise ValueError('Price after cutoff: ' + price['id'])
    tasks = unique(job['tasks'])
    selected = tasks[request['sas_task_id']]
    if selected['op'] != 'sas': raise ValueError('sas_task_id must select SAS operation')
    a = worker('aethryon', job)
    results = unique(a['results'])
    metric = results[request['sas_task_id']]
    reasons = []
    hard = []
    if any(check.get('status') == 'failed' for check in p.get('regulatory_scope', {}).get('checks', [])):
        hard.append('Declared mandatory technical failure; resolve applicability before recosting')
    for review in p.get('regulatory_scope', {}).get('rule_reviews', []):
        checked = review.get('source_checked_on')
        if checked and datetime.fromisoformat(checked).date() > cutoff.astimezone(timezone.utc).date():
            raise ValueError('Regulatory review after cutoff')
    if any(r['status'] in ('BLOCKED_CONTRADICTION', 'BLOCKED_CALCULATION') for r in a['results']):
        hard.append('AETHRYON contradiction or calculation failure')
    if any(r['status'] != 'calculated' for r in a['results']): reasons.append('AETHRYON metrics incomplete or excluded')
    if chronology_pending: reasons.append('FORGARYON evidence chronology incomplete')
    for e in native_evidence.values():
        if not e.get('source') or not e.get('locator'):
            reasons.append('Native evidence provenance incomplete: ' + e['id'])
        if e.get('status') == 'estimated' and not (e.get('method') and e.get('assumptions')):
            reasons.append('Estimated native evidence lacks method or assumptions: ' + e['id'])
        if e.get('status') == 'disputed': hard.append('Disputed FORGARYON evidence: ' + e['id'])
        elif e.get('status') not in ('observed', 'estimated'):
            reasons.append('Unresolved FORGARYON evidence: ' + e['id'])
    reviews = unique(request['reviews'], 'dimension')
    if set(reviews) != {'causal', 'mathematical', 'empirical', 'strategic'}:
        raise ValueError('Four review dimensions required')
    for review in reviews.values():
        if review['status'] == 'fail': hard.append('Review failed: ' + review['dimension'])
        elif review['status'] == 'pending': reasons.append('Review pending: ' + review['dimension'])
    gates = unique(request['gates'])
    if not {'evidence_sufficiency', 'scope_integrity', 'technical_constraints'} <= set(gates):
        raise ValueError('Evidence, scope and technical gates must be declared')
    for gate in gates.values():
        if gate['status'] == 'fail': hard.append('Gate failed: ' + gate['id'])
        elif gate['status'] == 'pending': reasons.append('Gate pending: ' + gate['id'])
    nox = selected['args'].get('nox') if metric['status'] == 'calculated' else None
    enhanced = nox is None or Decimal(str(nox)) > Decimal('0.80')
    if enhanced: reasons.append('Critical or unknown opacity; enhanced evidence review')
    field_bindings = []
    reserve = request['risk_reserve']
    unique(reserve['items'])
    if reserve['mode'] == 'preserve_native' and reserve['items']:
        raise ValueError('preserve_native cannot contain reserve items')
    if reserve['mode'] == 'documented_items':
        if not reserve['items']: raise ValueError('Documented reserve needs items')
        if Decimal(c['risk_fixed']) != 0: raise ValueError('Existing native reserve must be zero before explicit transfer; prevent double count')
        total = Decimal(0)
        causal_groups = set()
        for item in reserve['items']:
            if any(eid not in ae for eid in item['evidence_ids']): raise ValueError('Unresolved reserve evidence')
            item_groups = {ae[eid]['causal_group'] for eid in item['evidence_ids']}
            if item_groups & causal_groups: raise ValueError('Reserve causal group counted twice')
            causal_groups.update(item_groups)
            for eid in item['evidence_ids']:
                e = ae[eid]
                if e['status'] not in ('observed', 'estimated'): raise ValueError('Reserve evidence unresolved or disputed')
                for k in ('fact_date', 'publication_date', 'available_at'):
                    if e.get(k) is None or instant(e[k]) > cutoff: raise ValueError('Reserve evidence chronology invalid')
            total += Decimal(item['amount'])
        c['risk_fixed'] = format(total, 'f')
        field_bindings.append({'target': 'commercial.risk_fixed', 'method': 'sum_documented_amounts',
                               'currency': 'MXN', 'value': c['risk_fixed'], 'items': reserve['items']})
    required_modules = ['M00', 'M01', 'M02', 'M02C', 'M03', 'M04', 'M05', 'M06', 'M07', 'M08']
    deps = {'M00': [], 'M01': ['M00'], 'M02': ['M01'], 'M02C': ['M01', 'M02'],
            'M03': ['M02', 'M02C'], 'M04': ['M01', 'M03', 'M02C'], 'M05': ['M03', 'M04'],
            'M06': ['M05'], 'M07': ['M06'], 'M08': ['M07', 'M02C']}
    plan = {'schema_version': '1.0.0', 'policy_version': POLICY, 'project_id': request['project_id'],
            'request_sha256': input_hash, 'oryon_level': selected['args'].get('oryon_level'),
            'review_depth': 'enhanced' if enhanced else 'standard', 'field_bindings': field_bindings,
            'modules': [{'id': mid, 'depends_on': deps[mid], 'status': 'planned'} for mid in required_modules],
            'omitted': [{'id': 'M09', 'reason': 'No reconciled actuals in this request'},
                        {'id': 'M10', 'reason': 'Separate Report Studio renderer; handoff only'}],
            'external_action_authorized': False}
    contract('execution-plan.schema.json', plan)
    # A partial chronology cannot justify even a provisional price in this bridge.
    skip = bool(hard) or chronology_pending
    f = None if skip else worker('forgaryon', p)
    if f is not None and not f['ok']: hard.append('Native FORGARYON blocked calculation')
    if f is not None and f['ok'] and f['result']['state'] != 'E5': reasons.append('Native FORGARYON not E5')
    state = 'BLOCKED' if hard else 'WAITING_DATA' if chronology_pending else 'REVIEW' if reasons or request['case_kind'] == 'synthetic' else 'READY_INTERNAL'
    if p['estimate_stage'] == 'preliminary' and state == 'READY_INTERNAL': state = 'REVIEW'
    usable = bool(f and f['ok'] and not hard)
    # Native E5 is a prerequisite, never an instruction to send or buy.
    handoff = {'module': 'M10', 'renderer_executed': False, 'client_document': None,
               'internal_result_sha256': digest(f) if f else None,
               'candidate': 'M10-A' if usable and p['estimate_stage'] == 'preliminary' else None,
               'release_eligible': state == 'READY_INTERNAL' and p['estimate_stage'] == 'final_quote',
               'client_payload_generated': False,
               'note': 'Native result is INTERNAL; M10 must project commercial fields and verify layout.'}
    payload = {'bridge_version': VERSION, 'policy_version': POLICY, 'schema_version': '1.0.0',
               'run_id': request['run_id'], 'revision': request['revision'], 'previous_result_sha256': request['previous_result_sha256'],
               'input_sha256': input_hash, 'package_lock_sha256': lock_hash,
               'runtime': {'implementation': sys.implementation.name, 'python': sys.version.split()[0]},
               'case_kind': request['case_kind'], 'state': state, 'reasons': sorted(set(reasons + hard)),
               'aethryon': a, 'execution_plan': plan, 'forgaryon_project_sha256': digest(p),
               'forgaryon': f, 'report_handoff': handoff, 'external_action_authorized': False}
    result = {**payload, 'result_sha256': digest(payload)}
    contract('interop-result.schema.json', result)
    return result

def execute(request):
    with localcontext(CONTEXT): return _execute(request)

def dispatch(name, arguments):
    if name != 'framework_interop_execute':
        return {'ok': False, 'error': 'UNKNOWN_TOOL', 'external_action_authorized': False}
    try:
        contract('tool-arguments.schema.json', arguments)
        request = loads(arguments['request_json'])
        result = execute(request)
        return {'ok': result['state'] not in ('BLOCKED', 'WAITING_DATA'), 'result': result,
                'external_action_authorized': False}
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError, OSError, subprocess.SubprocessError, RecursionError) as exc:
        return {'ok': False, 'error': str(exc), 'result': None, 'external_action_authorized': False}
