"""Pure, offline, fail-closed contextual calibration. Standard library only.

No rates, prices, resource families or domain productivity assumptions in this module.
Decimal transformations use an isolated context; the frozen universal core remains exact-rational.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass
from decimal import Context, Decimal, ROUND_HALF_EVEN, FloatOperation, InvalidOperation, DivisionByZero, Overflow, localcontext
from pathlib import Path
from ._quantification_v1.core_engine import ContractValidator, PlanError, digest, load_json, instant, unique

ROOT = Path(__file__).resolve().parent.parent
ALGORITHM = 'context-calibration-1.0.0'
SCENARIOS = ('optimistic', 'base', 'stress')

def context():
    c = Context(prec=80, rounding=ROUND_HALF_EVEN, Emin=-999, Emax=999)
    for signal in (FloatOperation, InvalidOperation, DivisionByZero, Overflow): c.traps[signal] = True
    return c

def decimal_string(value):
    """80 significant digits internally; frozen core accepts 12 fractional places."""
    with localcontext(context()):
        original = value
        if abs(value) >= Decimal('1e18'): raise PlanError('CAL_RANGE: transformed amount >= 1e18')
        value = value.quantize(Decimal('0.000000000001'))
        if original > 0 and value == 0: raise PlanError('CAL_RANGE: positive amount rounded to zero')
        return format(value, 'f').rstrip('0').rstrip('.') if value else '0'

@dataclass(frozen=True)
class CalibrationParameter:
    id: str
    operation: str
    multiplier: Decimal

    @classmethod
    def load(cls, p):
        with localcontext(context()):
            if p['input_unit'] != p['output_unit']: raise PlanError('CAL_UNIT: implicit unit conversion forbidden')
            if p['operation'] == 'multiply': value = Decimal(p['factor'])
            elif p['operation'] == 'productivity':
                if not p['rate_unit'].endswith('/hour'): raise PlanError('CAL_UNIT: productivity rate must be work unit/hour')
                if Decimal(p['calibrated_rate']) <= 0 or Decimal(p['baseline_rate']) <= 0:
                    raise PlanError('CAL_RATE: productivity rates must be positive')
                value = Decimal(p['baseline_rate']) / Decimal(p['calibrated_rate'])
            elif p['operation'] == 'consumption':
                if Decimal(p['standard_rate']) <= 0: raise PlanError('CAL_RATE: standard consumption must be positive')
                value = Decimal(p['context_rate']) / Decimal(p['standard_rate'])
            else:
                if p['input_unit'] != '1': raise PlanError('CAL_UNIT: commercial rate is dimensionless')
                if Decimal(p['denominator']) <= 0: raise PlanError('CAL_RATE: denominator must be positive')
                value = Decimal(p['numerator']) / Decimal(p['denominator'])
                if value > 1: raise PlanError('CAL_RATE: commercial rate must be <= 1')
            if not value.is_finite() or value < 0: raise PlanError('CAL_RATE: finite nonnegative parameter required')
            return cls(p['id'],p['operation'],value)

def validate_context(c, *, domain, scope_id, currency, cutoff, trust_registry=None):
    schema = load_json((ROOT/'calibration-context.schema.json').read_text())
    ContractValidator(schema).validate(c)
    p = c['profile']
    if c['domain'] != domain or p['domain'] != domain: raise PlanError('CAL_DOMAIN: incompatible domain')
    if c['scope_id'] != scope_id or p['scope']['scope_id'] != scope_id: raise PlanError('CAL_SCOPE: incompatible scope')
    if p['scope']['currency'] != currency: raise PlanError('CAL_CURRENCY: no implicit FX conversion')
    if digest(p) != c['profile_sha256']: raise PlanError('CAL_HASH: profile changed')
    cut = instant(cutoff)
    if not instant(p['valid_from']) <= cut <= instant(p['valid_until']): raise PlanError('CAL_VALIDITY: profile expired/not yet valid')
    if instant(p['created_at']) > cut: raise PlanError('CAL_LOOKAHEAD: future profile')
    if not instant(p['valid_from']) <= instant(p['created_at']) <= instant(p['valid_until']):
        raise PlanError('CAL_VALIDITY: profile creation outside validity window')
    history = unique(p['history'],'historical reference')
    params = unique(p['parameters'],'calibration parameter')
    projects = {h['independent_project_id'] for h in history.values()}
    fit = p['fit']; training = set(fit['training_project_ids']); validation = set(fit['validation_project_ids'])
    if training & validation: raise PlanError('CAL_LEAKAGE: project used for both fit and independent validation')
    if training | validation != projects or fit['independent_project_count'] != len(projects):
        raise PlanError('CAL_SAMPLE: independent project counts/references do not reconcile')
    for h in history.values():
        if not instant(h['event_at']) <= instant(h['available_at']) <= cut:
            raise PlanError('CAL_LOOKAHEAD: historical evidence not available at cutoff')
        if instant(h['available_at']) > instant(p['created_at']): raise PlanError('CAL_LOOKAHEAD: fit predates evidence')
    for item in params.values():
        if not set(item['historical_reference_ids']) <= set(history): raise PlanError('CAL_REFERENCE: parameter source missing')
        if any(history[r]['independent_project_id'] not in training for r in item['historical_reference_ids']):
            raise PlanError('CAL_LEAKAGE: parameter fitted on independent validation data')
        CalibrationParameter.load(item)
    referenced = {b['parameter_id'] for b in c['bindings']} | {r['profit_rate_parameter_id'] for r in p['commercial_line_rules']}
    if referenced != set(params):
        raise PlanError('CAL_COVERAGE: unknown or unused parameter')
    mode, level = c['mode'], p['validation_level']
    if mode == 'synthetic':
        if level != 'synthetic' or any(h['record_kind'] != 'synthetic' for h in history.values()):
            raise PlanError('CAL_SYNTHETIC: synthetic mode requires synthetic evidence')
    elif mode == 'historical_reproduction':
        if level != 'quote_replay' or any(h['record_kind'] != 'historical_quote' for h in history.values()):
            raise PlanError('CAL_REPLAY: quote reproduction requires quote evidence')
    else:
        if level != 'independent_cost_validation' or not validation or any(h['record_kind'] != 'actual_cost' for h in history.values()):
            raise PlanError('CAL_NOT_VALIDATED: independent actual-cost validation required for estimates')
        # Registry is supplied by a trusted host, never read from the untrusted plan.
        if not isinstance(trust_registry,dict) or set(trust_registry) != {'version','approved_profile_sha256','minimum_validation_projects'}:
            raise PlanError('CAL_TRUST: external approval registry required')
        if not isinstance(trust_registry['version'],str) or not trust_registry['version']:
            raise PlanError('CAL_TRUST: registry version required')
        approved=trust_registry['approved_profile_sha256']
        import re
        if type(approved) is not list or any(type(x) is not str or not re.fullmatch('[a-f0-9]{64}',x) for x in approved) or len(set(approved))!=len(approved):
            raise PlanError('CAL_TRUST: explicit unique digest list required')
        minimum = trust_registry['minimum_validation_projects']
        if type(minimum) is not int or minimum < 1: raise PlanError('CAL_TRUST: invalid sample policy')
        if c['profile_sha256'] not in trust_registry['approved_profile_sha256'] or len(validation) < minimum:
            raise PlanError('CAL_TRUST: profile not approved or insufficient independent validation')
    return p, params

def apply_calibration(plan, *, trust_registry=None):
    """Validate all bindings against the original snapshot, then return a new UQ2 plan."""
    c = plan['calibration_context']
    profile, parameters = validate_context(c,domain=plan['deployment_plan']['domain'],scope_id=plan['calibration_scope_id'],
        currency=plan['currency'],cutoff=plan['evidence_cutoff'],trust_registry=trust_registry)
    if (c['mode']=='synthetic') != (plan['case_kind']=='synthetic'):
        raise PlanError('CAL_CASE_KIND: synthetic/live mode mismatch')
    # Historical commercial reproduction uses the separate explicit legacy adapter.
    if c['mode']=='historical_reproduction': raise PlanError('CAL_ADAPTER: use replay_historical.py for quote reproduction')
    resources = unique(plan['resources'],'resource'); variables = unique(plan['variables'],'variable')
    tasks = unique(plan['deployment_plan']['tasks'],'task')
    rules = {tuple(r[k] for k in ('kind','modality','subtype','unit')) for r in profile['scope']['resource_rules']}
    for r in resources.values():
        if tuple(r[k] for k in ('kind','modality','subtype','unit')) not in rules:
            raise PlanError('CAL_RESOURCE: resource outside profile scope: '+r['id'])
    if profile['commercial_line_rules']: raise PlanError('CAL_ADAPTER: commercial rules require historical adapter')
    transformed = copy.deepcopy(plan); targets = set(); changes = []
    outvars = {v['id']:v for v in transformed['variables']}
    outtasks = {t['id']:t for t in transformed['deployment_plan']['tasks']}
    for b in c['bindings']:
        key = (b['target_kind'],b['target_id'])
        if key in targets: raise PlanError('CAL_DOUBLE_APPLY: one operation per target; compose offline with evidence')
        targets.add(key)
        item = parameters[b['parameter_id']]; param = CalibrationParameter.load(item)
        if param.operation=='commercial_rate' or b['target_kind']=='commercial_field':
            raise PlanError('CAL_ADAPTER: no commercial-field calibration in universal quantity core')
        if not set(b['resource_ids']) <= set(resources): raise PlanError('CAL_RESOURCE: missing bound resource')
        if b['target_kind']=='variable':
            if b['target_id'] not in variables: raise PlanError('CAL_TARGET: variable missing')
            v = variables[b['target_id']]
            users = {r['id'] for r in resources.values() if r['price_variable_id']==v['id']}
            users |= {n['resource_id'] for n in plan['nodes'] if n['kind']=='resource_use' and n['quantity_variable_id']==v['id']}
            if users != set(b['resource_ids']): raise PlanError('CAL_SHARED_TARGET: all variable consumers must be bound')
            # Assembly multipliers have wider effects than a resource variable; refuse implicit fan-out.
            if any(e['multiplier_variable_id']==v['id'] for n in plan['nodes'] if n['kind']=='assembly' for e in n['children']):
                raise PlanError('CAL_TARGET: assembly multiplier is not a calibratable resource variable')
            if v['unit'] != item['input_unit']: raise PlanError('CAL_UNIT: variable/parameter mismatch')
            is_price = any(r['price_variable_id']==v['id'] for r in resources.values())
            if is_price and param.operation != 'multiply': raise PlanError('CAL_PRICE: price supports explicit multiplier only')
            if param.operation=='productivity':
                if v['unit']!='hour' or any(resources[r]['kind']!='human_time' for r in users):
                    raise PlanError('CAL_PRODUCTIVITY: productivity requires human-hour quantity')
            if param.operation=='consumption' and any(resources[r]['kind']!='consumable' for r in users):
                raise PlanError('CAL_CONSUMPTION: consumption requires consumable quantity')
            with localcontext(context()):
                after = {s:decimal_string(Decimal(v['values'][s])*param.multiplier) for s in SCENARIOS}
            outvars[v['id']]['values'] = after
            changes.append({'target':key,'parameter_id':param.id,'before':v['values'],'after':after})
        else:
            if b['target_id'] not in tasks: raise PlanError('CAL_TARGET: task missing')
            t = tasks[b['target_id']]
            if item['input_unit']!='hour': raise PlanError('CAL_UNIT: task duration must be hour')
            owners = {n['resource_id'] for n in plan['nodes'] if n['kind']=='resource_use' and n['id'] in t['quantified_node_ids']}
            if owners != set(b['resource_ids']): raise PlanError('CAL_TASK: duration/resource ownership mismatch')
            if param.operation=='consumption': raise PlanError('CAL_TASK: consumption cannot adjust duration')
            with localcontext(context()): after = decimal_string(Decimal(t['duration_hours'])*param.multiplier)
            outtasks[t['id']]['duration_hours']=after
            changes.append({'target':key,'parameter_id':param.id,'before':t['duration_hours'],'after':after})
    transformed.pop('calibration_context'); transformed.pop('calibration_scope_id'); transformed['schema_version']='FORGARYON-UQ-2.0.0'
    audit={'algorithm':ALGORITHM,'profile_id':profile['profile_id'],'profile_version':profile['version'],
        'profile_sha256':c['profile_sha256'],'mode':c['mode'],'validation_level':profile['validation_level'],
        'decimal_precision':80,'handoff_fraction_digits':12,'handoff_rounding':'ROUND_HALF_EVEN',
        'trust_registry_sha256':digest(trust_registry) if trust_registry is not None else None,
        'historical_reference_ids':sorted(h['id'] for h in profile['history']),
        'changes':[{**x,'target':list(x['target'])} for x in changes],
        'calibrated_plan_sha256':digest(transformed),'limitations':profile['limitations']}
    return transformed,audit
