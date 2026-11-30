#!/usr/bin/env python3
"""Portable FORGARYON interface for Claude or another execution host. Python 3.9+."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ADAPTER_VERSION = '2.3.1'
sys.path.insert(0, str(ROOT))
from engine import run, VERSION, quantity, Invalid
from budget import compare_alternative
from compliance import assess
from math_tools import electrical, cashflow, backtest

OPERATIONS = ('calculate', 'replay', 'compare', 'compliance', 'quantity',
              'electrical', 'cashflow', 'backtest', 'init', 'doctor')

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(',', ':')).encode()).hexdigest()

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def current_project(p):
    if not isinstance(p, dict) or p.get('schema_version') != VERSION:
        raise ValueError('New calculations require schema_version '+VERSION+'. Use replay only for declared historical reproduction.')
    if p.get('purpose') == 'historical_reproduction':
        raise ValueError('Use replay for historical reproduction, not calculate/compare.')
    return p

def template():
    return {
        'schema_version': VERSION, 'project_id': 'REPLACE_PROJECT_ID',
        'scope_version': '1', 'date': datetime.date.today().isoformat(),
        'currency': 'MXN', 'purpose': 'new_quote', 'budget': None,
        'budget_basis': 'gross', 'estimate_stage': 'preliminary',
        'design': {'basis': 'PENDING scope and site evidence', 'status': 'provisional',
                   'required_coverage': [], 'issues': [{'id': 'INTAKE', 'status': 'pending',
                   'detail': 'Complete scope, location, quantities, materials and prices before costing.'}]},
        'evidence': [], 'prices': [], 'lines': [], 'essential_coverage': [],
        'commercial': {'commercial_model': 'standard_company', 'indirect_rate': None,
                       'indirect_fixed': None, 'finance_fixed': None, 'risk_fixed': None,
                       'profit_mode': 'markup', 'profit_rate': '0.40',
                       'commission_rate': '0', 'vat': None},
        'regulatory_scope': {'jurisdiction': {'country': 'MX', 'state': None, 'municipality': None},
                             'use_cases': [], 'processes': [], 'hazards': [], 'features': [],
                             'declared_processes_complete': False, 'declared_hazards_complete': False,
                             'comparison_years': None, 'required_material_zones': [],
                             'rule_reviews': [], 'checks': [], 'material_zones': []},
        'responsible_approval': False, 'price_review_approved': False,
        'budget_overrun_approval': False
    }

def doctor():
    manifest = load(ROOT/'MANIFEST.json')
    mismatches = []
    for entry in manifest['files']:
        path = ROOT/entry['path']
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            mismatches.append(entry['path'])
    return {'status': 'PASS' if not mismatches else 'FAIL', 'python': sys.version.split()[0],
            'core_version': VERSION, 'files_checked': len(manifest['files']),
            'mismatches': mismatches, 'network_required': False,
            'note': 'Integrity against bundled manifest, not independent publisher authentication.'}

def execute(operation, payload=None):
    """Tool host entry point. Return JSON-compatible envelope; no model/API calls."""
    payload = {} if payload is None else payload
    envelope = {'adapter': ADAPTER_VERSION, 'core_runtime': VERSION, 'operation': operation,
                'input_sha256': digest(payload), 'ok': False, 'result': None, 'errors': []}
    try:
        if operation not in OPERATIONS: raise ValueError('Unsupported operation')
        if not isinstance(payload, dict): raise ValueError('Payload must be a JSON object')
        if operation == 'init': result = template()
        elif operation == 'doctor': result = doctor()
        elif operation == 'calculate': result = run(current_project(payload['project']))
        elif operation == 'replay':
            p = payload['project']
            if p.get('purpose') != 'historical_reproduction':
                raise ValueError('Replay requires purpose historical_reproduction')
            result = run(p)
        elif operation == 'compare':
            result = compare_alternative(current_project(payload['base']),
                                         current_project(payload['candidate']), run)
        elif operation == 'compliance':
            p = current_project(payload['project'])
            result = assess(p, load(ROOT/'regulatory_rules.json')['rules'])
        elif operation == 'quantity':
            q, unit = quantity(payload['generator']); result = {'quantity': str(q), 'unit': unit}
        elif operation == 'electrical': result = electrical(payload['equipment'])
        elif operation == 'cashflow': result = cashflow(payload['periods'])
        elif operation == 'backtest': result = backtest(payload['rows'])
        envelope['result'] = result
        envelope['ok'] = result.get('state') != 'BLOCKED' and result.get('status') not in ('FAIL', 'BLOCKED')
        envelope['provisional'] = result.get('state') == 'E3' or result.get('status') == 'REVIEW'
        if result.get('state') == 'BLOCKED': envelope['errors'] = result.get('issues', [])
        if result.get('status') == 'BLOCKED': envelope['errors'] = result.get('issues', [])
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError) as exc:
        envelope['errors'] = [str(exc)]
    return envelope

def save(path, data, force=False):
    """Atomic write; preserve existing files unless explicitly requested."""
    path = Path(path)
    if path.exists() and not force: raise ValueError('Output exists; choose a new version or pass --force')
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.forgaryon-', suffix='.tmp', delete=False) as tmp:
            name = tmp.name
            json.dump(data, tmp, ensure_ascii=False, indent=2); tmp.write('\n')
        os.replace(name, path)
    finally:
        if name and Path(name).exists(): Path(name).unlink()

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=OPERATIONS)
    parser.add_argument('--input', help='Project JSON, or operation payload for math tools')
    parser.add_argument('--candidate', help='Alternative project JSON; compare only')
    parser.add_argument('--output', help='Result file; otherwise write JSON to stdout')
    parser.add_argument('--force', action='store_true', help='Explicitly replace an existing output file')
    args = parser.parse_args(argv)
    try:
        if args.operation in ('init', 'doctor'): payload = {}
        elif not args.input: raise ValueError('--input is required')
        elif args.operation == 'compare':
            if not args.candidate: raise ValueError('--candidate is required')
            payload = {'base': load(args.input), 'candidate': load(args.candidate)}
        elif args.operation in ('calculate', 'replay', 'compliance'): payload = {'project': load(args.input)}
        else: payload = load(args.input)
        result = execute(args.operation, payload)
        # init is a usable input project, not a result envelope.
        output = result['result'] if args.operation == 'init' and result['ok'] else result
        if args.output: save(args.output, output, args.force)
        else: print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0 if result['ok'] else 2
    except (ValueError, TypeError, OSError) as exc:
        print(json.dumps({'ok': False, 'errors': [str(exc)]}, ensure_ascii=False), file=sys.stderr)
        return 2

if __name__ == '__main__': sys.exit(main())
