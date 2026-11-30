"""FORGARYON Universal Quantification 0.1.0 — standard library, Python 3.9+.

Three deterministic scenarios, exact rational arithmetic, finite assembly DAG,
calendar billing and explicit qualitative-risk policy. No network, DB or LLM.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
from dataclasses import dataclass
from datetime import date, datetime
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys
from types import MappingProxyType
from typing import Mapping, Tuple, Union

VERSION = '0.1.0'
SCENARIOS = ('optimistic', 'base', 'stress')
MAX_EVENTS = 200000
MAX_RATIONAL_BITS = 4096
ROOT = Path(__file__).resolve().parent


class PlanError(ValueError):
    """Explicit contract/business failure. No partial business total is returned."""


def canonical(value):
    def check(v):
        if type(v) not in (dict, list, str, int, bool, type(None)):
            raise PlanError('Only JSON primitives; decimal amounts must be strings')
        if isinstance(v, dict):
            if any(type(k) is not str for k in v): raise PlanError('String JSON keys required')
            for child in v.values(): check(child)
        elif isinstance(v, list):
            for child in v: check(child)
    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value): return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()


def load_json(text):
    if len(text.encode('utf-8')) > 10 * 1024 * 1024: raise PlanError('JSON input exceeds 10 MiB')
    def pairs(rows):
        out = {}
        for k, v in rows:
            if k in out: raise PlanError('Duplicate JSON key: ' + k)
            out[k] = v
        return out
    def reject(value): raise PlanError('Noninteger JSON number forbidden: ' + value)
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_float=reject, parse_constant=reject)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise PlanError('Invalid JSON: ' + str(exc)) from exc


class ContractValidator:
    """Validator for precisely the subset used by the supplied 2020-12 schema.

    Not a general-purpose JSON Schema implementation. Unknown schema keywords
    are rejected so future schema edits cannot silently weaken validation.
    """
    KEYWORDS = {'$schema', '$id', '$defs', '$ref', 'title', 'description', 'type',
                'properties', 'required', 'additionalProperties', 'items', 'minItems',
                'maxItems', 'uniqueItems', 'minLength', 'maxLength', 'pattern',
                'minimum', 'maximum', 'enum', 'const', 'oneOf'}

    def __init__(self, schema):
        self.schema = schema
        self._check_schema(schema)

    def _check_schema(self, s):
        if not isinstance(s, dict): raise PlanError('Object schemas required')
        if set(s) - self.KEYWORDS: raise PlanError('Unsupported schema keyword')
        if '$ref' in s and not s['$ref'].startswith('#/$defs/'):
            raise PlanError('Only local definition references are supported')
        for key in ('$defs', 'properties'):
            for child in s.get(key, {}).values(): self._check_schema(child)
        if 'items' in s: self._check_schema(s['items'])
        for child in s.get('oneOf', []): self._check_schema(child)

    def validate(self, value):
        canonical(value)  # Reject floats, Decimal objects and non-JSON values even via Python API.
        self._validate(value, self.schema, '$')

    def _validate(self, value, s, path):
        if '$ref' in s:
            name = s['$ref'].split('/')[-1]
            if name not in self.schema['$defs']: raise PlanError('Unresolved schema reference')
            self._validate(value, self.schema['$defs'][name], path)
        if 'oneOf' in s:
            valid = 0
            for branch in s['oneOf']:
                try: self._validate(value, branch, path); valid += 1
                except PlanError: pass
            if valid != 1: raise PlanError(path + ': exactly one typed variant required')
        if 'type' in s:
            types = s['type'] if isinstance(s['type'], list) else [s['type']]
            checks = {'object': type(value) is dict, 'array': type(value) is list,
                      'string': type(value) is str, 'integer': type(value) is int,
                      'boolean': type(value) is bool, 'null': value is None}
            if not any(checks[t] for t in types): raise PlanError(path + ': wrong type')
        if 'const' in s and (type(value) is not type(s['const']) or value != s['const']):
            raise PlanError(path + ': unexpected constant')
        if 'enum' in s and not any(type(value) is type(x) and value == x for x in s['enum']):
            raise PlanError(path + ': unsupported value')
        if isinstance(value, dict):
            missing = set(s.get('required', [])) - set(value)
            if missing: raise PlanError(path + ': missing ' + ','.join(sorted(missing)))
            props = s.get('properties', {})
            if s.get('additionalProperties') is False and set(value) - set(props):
                raise PlanError(path + ': unknown fields ' + ','.join(sorted(set(value) - set(props))))
            for k, child in value.items():
                if k in props: self._validate(child, props[k], path + '.' + k)
        if isinstance(value, list):
            if not s.get('minItems', 0) <= len(value) <= s.get('maxItems', len(value)):
                raise PlanError(path + ': invalid item count')
            if s.get('uniqueItems') and len({canonical(x) for x in value}) != len(value):
                raise PlanError(path + ': duplicate items')
            if 'items' in s:
                for i, child in enumerate(value): self._validate(child, s['items'], path + '[' + str(i) + ']')
        if isinstance(value, str):
            if not s.get('minLength', 0) <= len(value) <= s.get('maxLength', len(value)):
                raise PlanError(path + ': invalid text length')
            if 'pattern' in s and not re.search(s['pattern'], value): raise PlanError(path + ': invalid format')
        if type(value) is int and not s.get('minimum', value) <= value <= s.get('maximum', value):
            raise PlanError(path + ': integer outside bounds')


def bounded(value):
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > MAX_RATIONAL_BITS:
        raise PlanError('Exact arithmetic exceeds declared rational-bit limit')
    return value


def rational(value): return Fraction(value)  # Called only after decimal-string validation.


def exact(value): return {'numerator': str(value.numerator), 'denominator': str(value.denominator)}


def minor_units(value, digits):
    """Exact nearest-even rounding; no division through float or Decimal context."""
    numerator = value.numerator * 10 ** digits
    quotient, remainder = divmod(numerator, value.denominator)
    if 2 * remainder > value.denominator or (2 * remainder == value.denominator and quotient % 2):
        quotient += 1
    return quotient


def money(value, digits):
    if not digits: return str(value)
    whole, part = divmod(value, 10 ** digits)
    return str(whole) + '.' + str(part).zfill(digits)


def instant(value):
    try: dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc: raise PlanError('Invalid evidence timestamp') from exc
    if dt.tzinfo is None: raise PlanError('Explicit timezone required')
    return dt


def unique(rows, label):
    result = {}
    for row in rows:
        if row['id'] in result: raise PlanError('Duplicate ' + label + ': ' + row['id'])
        result[row['id']] = row
    return result


@dataclass(frozen=True)
class Variable:
    id: str
    unit: str
    values: Tuple[Fraction, Fraction, Fraction]

    def value(self, scenario): return self.values[SCENARIOS.index(scenario)]


@dataclass(frozen=True)
class Resource:
    id: str
    kind: str
    unit: str
    price_variable_id: str
    price_basis_quantity: Fraction


@dataclass(frozen=True)
class Schedule:
    months: Tuple[int, ...]

    @classmethod
    def parse(cls, data, horizon):
        if data['kind'] == 'one_time':
            if data['month'] >= horizon: raise PlanError('One-time charge outside horizon')
            return cls((data['month'],))
        start, end, step = data['start_month'], data['end_month_exclusive'], data['interval_months']
        if not 0 <= start < end <= horizon: raise PlanError('Invalid recurrence window')
        # Monthly or annual invoices in advance; no implicit daily proration.
        return cls(tuple(range(start, end, step)))


@dataclass(frozen=True)
class ResourceUse:
    id: str
    resource_id: str
    quantity_variable_id: str
    cost_class: str
    schedule: Schedule
    risk_ids: Tuple[str, ...]


@dataclass(frozen=True)
class Edge:
    node_id: str
    multiplier_variable_id: str


@dataclass(frozen=True)
class Assembly:
    id: str
    children: Tuple[Edge, ...]


Node = Union[Assembly, ResourceUse]


@dataclass(frozen=True)
class CostVector:
    capex_base: Fraction = Fraction(0)
    capex_risk: Fraction = Fraction(0)
    opex_base: Fraction = Fraction(0)
    opex_risk: Fraction = Fraction(0)

    def values(self): return (self.capex_base, self.capex_risk, self.opex_base, self.opex_risk)
    def plus(self, other): return CostVector(*(bounded(a + b) for a, b in zip(self.values(), other.values())))
    def scale(self, factor): return CostVector(*(bounded(x * factor) for x in self.values()))
    def export_exact(self): return {k: exact(v) for k, v in zip(('capex_base', 'capex_risk', 'opex_base', 'opex_risk'), self.values())}


@dataclass(frozen=True)
class RiskTranslation:
    rate: Fraction
    capped: bool
    components: Tuple[Tuple[str, str, str, str], ...]

    def export(self):
        return {'effective_rate': exact(self.rate), 'cap_applied': self.capped,
                'components': [{'risk_id': i, 'dimension_id': d, 'level': l, 'rate': r}
                               for i, d, l, r in self.components]}


class RiskTranslator:
    def __init__(self, policy, risks):
        self.dimensions = MappingProxyType(unique(policy['dimensions'], 'risk dimension'))
        self.risks = MappingProxyType(unique(risks, 'risk variable'))
        self.cap = rational(policy['cap_rate'])
        for dimension in self.dimensions.values():
            rates = [rational(dimension['rates'][level]) for level in ('BAJO', 'MEDIO', 'ALTO')]
            if not rates[0] <= rates[1] <= rates[2]: raise PlanError('Risk rates must be ordered BAJO <= MEDIO <= ALTO')
        for risk in self.risks.values():
            if risk['dimension_id'] not in self.dimensions: raise PlanError('Unmapped risk dimension')
            if risk['level'] == 'DESCONOCIDO': raise PlanError('Unknown qualitative risk; no numeric imputation')

    def translate(self, ids):
        total = Fraction(0); components = []; seen = set()
        for rid in sorted(ids):
            if rid not in self.risks: raise PlanError('Unresolved risk reference: ' + rid)
            r = self.risks[rid]; dimension = r['dimension_id']
            if dimension in seen: raise PlanError('Same risk dimension applied twice to a resource use')
            seen.add(dimension)
            text = self.dimensions[dimension]['rates'][r['level']]
            total = bounded(total + rational(text))
            components.append((rid, dimension, r['level'], text))
        return RiskTranslation(min(total, self.cap), total > self.cap, tuple(components))


class UniversalEngine:
    def __init__(self, plan):
        schema = load_json((ROOT / 'execution-plan.schema.json').read_text(encoding='utf-8'))
        ContractValidator(schema).validate(plan)
        self.plan = copy.deepcopy(plan)
        p = self.plan
        self.months = p['horizon']['months']; self.digits = p['minor_unit_digits']
        try: start = date.fromisoformat(p['horizon']['start_date'])
        except ValueError as exc: raise PlanError('Invalid horizon start date') from exc
        self.periods = []
        for i in range(self.months):
            year, month = divmod(start.year * 12 + start.month - 1 + i, 12)
            if year > 9999: raise PlanError('Calendar horizon exceeds year 9999')
            self.periods.append(f'{year:04d}-{month + 1:02d}')
        evidence = unique(p['evidence'], 'evidence')
        cutoff = instant(p['evidence_cutoff'])
        for e in evidence.values():
            if any(instant(e[k]) > cutoff for k in ('fact_date', 'publication_date', 'available_at')):
                raise PlanError('Evidence after cutoff: ' + e['id'])
        def references(ids):
            for eid in ids:
                if eid not in evidence: raise PlanError('Unresolved evidence: ' + eid)
                e = evidence[eid]
                if e['status'] not in ('observed', 'estimated'): raise PlanError('Unresolved/disputed evidence: ' + eid)
                if e['status'] == 'estimated' and not (e['method'] and e['assumptions']):
                    raise PlanError('Estimated evidence needs method and assumptions: ' + eid)
        raw_vars = unique(p['variables'], 'variable')
        variables = {}
        for v in raw_vars.values():
            references(v['evidence_ids'])
            values = tuple(rational(v['values'][s]) for s in SCENARIOS)
            if not values[0] <= values[1] <= values[2]: raise PlanError('Scenario range must be ordered: ' + v['id'])
            variables[v['id']] = Variable(v['id'], v['unit'], values)
        self.variables = MappingProxyType(variables)
        raw_resources = unique(p['resources'], 'resource')
        resources = {}
        used_vars = set()
        for r in raw_resources.values():
            references(r['evidence_ids'])
            price = self._variable(r['price_variable_id'])
            if price.unit != p['currency']: raise PlanError('Price variable must use project currency')
            basis = rational(r['price_basis_quantity'])
            if basis <= 0: raise PlanError('Positive price basis quantity required')
            resources[r['id']] = Resource(r['id'], r['kind'], r['unit'], price.id, basis)
            used_vars.add(price.id)
        self.resources = MappingProxyType(resources)
        references(p['risk_policy']['evidence_ids'])
        for r in p['risk_variables']: references(r['evidence_ids'])
        translator = RiskTranslator(p['risk_policy'], p['risk_variables'])
        raw_nodes = unique(p['nodes'], 'node')
        nodes = {}; rates = {}; used_resources = set(); used_risks = set()
        for n in raw_nodes.values():
            references(n['evidence_ids'])
            if n['kind'] == 'assembly':
                children = []; child_ids = set()
                for edge in n['children']:
                    if edge['node_id'] not in raw_nodes: raise PlanError('Dangling child reference')
                    if edge['node_id'] in child_ids: raise PlanError('Duplicate child; use an explicit multiplier')
                    child_ids.add(edge['node_id'])
                    var = self._variable(edge['multiplier_variable_id'])
                    if var.unit != '1': raise PlanError('Assembly multiplier must be dimensionless unit "1"')
                    used_vars.add(var.id); children.append(Edge(edge['node_id'], var.id))
                nodes[n['id']] = Assembly(n['id'], tuple(sorted(children, key=lambda e: e.node_id)))
            else:
                if n['resource_id'] not in resources: raise PlanError('Unknown resource')
                resource = resources[n['resource_id']]
                qty = self._variable(n['quantity_variable_id'])
                if qty.unit != resource.unit: raise PlanError('Quantity/resource unit mismatch: ' + n['id'])
                used_vars.add(qty.id); used_resources.add(resource.id); used_risks.update(n['risk_ids'])
                rates[n['id']] = translator.translate(n['risk_ids'])
                nodes[n['id']] = ResourceUse(n['id'], resource.id, qty.id, n['cost_class'],
                                            Schedule.parse(n['schedule'], self.months), tuple(n['risk_ids']))
        if used_vars != set(variables): raise PlanError('Unused variables are not permitted')
        if used_resources != set(resources): raise PlanError('Unused resources are not permitted')
        if used_risks != set(translator.risks): raise PlanError('Every risk variable must have an explicit cost target')
        self.nodes = MappingProxyType(nodes); self.rates = MappingProxyType(rates)
        self.root_id = p['root_node_id']
        if self.root_id not in nodes: raise PlanError('Root node not found')
        self.order = self._postorder()
        if len(self.order) != len(nodes): raise PlanError('Unreachable/orphan nodes are not permitted')
        self.leaves = tuple(sorted((n for n in nodes.values() if isinstance(n, ResourceUse)), key=lambda n: n.id))
        if sum(len(n.schedule.months) for n in self.leaves) > MAX_EVENTS:
            raise PlanError('Billing event count exceeds 200000')

    def _variable(self, identifier):
        if identifier not in self.variables: raise PlanError('Unknown variable: ' + identifier)
        return self.variables[identifier]

    def _postorder(self):
        # Explicit DFS frames: finite recursive semantics without Python recursion.
        state = {}; order = []; stack = [(self.root_id, 0)]
        while stack:
            nid, index = stack[-1]
            node = self.nodes[nid]
            if nid not in state: state[nid] = 1
            children = node.children if isinstance(node, Assembly) else ()
            if index < len(children):
                child = children[index].node_id; stack[-1] = (nid, index + 1)
                if state.get(child) == 1: raise PlanError('Assembly cycle detected: ' + child)
                if state.get(child) != 2: stack.append((child, 0))
            else:
                state[nid] = 2; order.append(nid); stack.pop()
        return tuple(order)

    def _leaf_cost(self, node, scenario):
        r = self.resources[node.resource_id]
        quantity = self.variables[node.quantity_variable_id].value(scenario)
        price = self.variables[r.price_variable_id].value(scenario)
        base = bounded(quantity * price / r.price_basis_quantity)
        contingency = bounded(base * self.rates[node.id].rate)
        return base, contingency

    def scenario(self, scenario):
        if scenario not in SCENARIOS: raise PlanError('Unknown scenario')
        rollups = {}
        for nid in self.order:
            node = self.nodes[nid]
            if isinstance(node, ResourceUse):
                base, risk = self._leaf_cost(node, scenario)
                total = (CostVector(base, risk) if node.cost_class == 'capex' else CostVector(Fraction(0), Fraction(0), base, risk))
                rollups[nid] = total.scale(Fraction(len(node.schedule.months)))
            else:
                total = CostVector()
                for edge in node.children:
                    total = total.plus(rollups[edge.node_id].scale(self.variables[edge.multiplier_variable_id].value(scenario)))
                rollups[nid] = total
        weights = {nid: Fraction(0) for nid in self.order}; weights[self.root_id] = Fraction(1)
        for nid in reversed(self.order):
            node = self.nodes[nid]
            if isinstance(node, Assembly):
                for edge in node.children:
                    factor = self.variables[edge.multiplier_variable_id].value(scenario)
                    weights[edge.node_id] = bounded(weights[edge.node_id] + weights[nid] * factor)
        # Round only the project-aggregated resource-use invoice components.
        buckets = [[0, 0, 0, 0] for _ in range(self.months)]
        ledger = []; raw_check = CostVector()
        for leaf in self.leaves:
            resource = self.resources[leaf.resource_id]
            unit_base, unit_risk = self._leaf_cost(leaf, scenario)
            base = bounded(unit_base * weights[leaf.id]); risk = bounded(unit_risk * weights[leaf.id])
            base_minor, risk_minor = minor_units(base, self.digits), minor_units(risk, self.digits)
            idx = 0 if leaf.cost_class == 'capex' else 2
            vector = CostVector(base, risk) if idx == 0 else CostVector(Fraction(0), Fraction(0), base, risk)
            raw_check = raw_check.plus(vector.scale(Fraction(len(leaf.schedule.months))))
            for month in leaf.schedule.months:
                buckets[month][idx] += base_minor; buckets[month][idx + 1] += risk_minor
                ledger.append({'month': month, 'period': self.periods[month], 'node_id': leaf.id,
                    'resource_id': resource.id, 'resource_kind': resource.kind, 'cost_class': leaf.cost_class,
                    'quantity': exact(bounded(self.variables[leaf.quantity_variable_id].value(scenario) * weights[leaf.id])),
                    'unit': resource.unit, 'assembly_multiplicity': exact(weights[leaf.id]),
                    'price_variable_id': resource.price_variable_id,
                    'quantity_variable_id': leaf.quantity_variable_id,
                    'price_basis_quantity': exact(resource.price_basis_quantity),
                    'risk_translation': self.rates[leaf.id].export(),
                    'unrounded_base': exact(base), 'unrounded_contingency': exact(risk),
                    'base_cost': money(base_minor, self.digits), 'contingency': money(risk_minor, self.digits),
                    'total_cost': money(base_minor + risk_minor, self.digits)})
        if raw_check != rollups[self.root_id]: raise PlanError('Internal assembly reconciliation failed')
        def export_bucket(v):
            def section(offset):
                a, b = v[offset], v[offset + 1]
                return {'base_cost': money(a, self.digits), 'contingency': money(b, self.digits),
                        'total_cost': money(a + b, self.digits)}
            return {'capex': section(0), 'opex': section(2), 'total_cost': money(sum(v), self.digits)}
        monthly = [{'month': i, 'period': self.periods[i], **export_bucket(bucket)} for i, bucket in enumerate(buckets)]
        return {'scenario': scenario, 'totals': export_bucket([sum(b[i] for b in buckets) for i in range(4)]),
                'monthly_cashflow': monthly, 'ledger': sorted(ledger, key=lambda x: (x['month'], x['node_id'])),
                'node_unit_rollups_unrounded': [{'node_id': nid, **rollups[nid].export_exact()} for nid in sorted(rollups)],
                'reconciliation': 'PASS: exact bottom-up root equals exact project leaf rollup; displayed totals sum rounded ledger components'}

    def run(self, parallel=True):
        if parallel:
            with ThreadPoolExecutor(max_workers=3) as pool:
                outputs = list(pool.map(self.scenario, SCENARIOS))
        else: outputs = [self.scenario(s) for s in SCENARIOS]
        files = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                 for name in ('core_engine.py', 'execution-plan.schema.json')}
        payload = {'engine': 'FORGARYON-UNIVERSAL', 'engine_version': VERSION,
            'schema_version': self.plan['schema_version'], 'project_id': self.plan['project_id'],
            'revision': self.plan['revision'], 'input_sha256': digest(self.plan), 'implementation_sha256': digest(files),
            'implementation_files': files,
            'python': {'implementation': sys.implementation.name, 'version': sys.version.split()[0]},
            'currency': self.plan['currency'], 'minor_unit_digits': self.digits,
            'horizon': self.plan['horizon'], 'evidence_cutoff': self.plan['evidence_cutoff'],
            'risk_policy': {'id': self.plan['risk_policy']['id'], 'version': self.plan['risk_policy']['version'],
                            'status': self.plan['risk_policy']['status'], 'sha256': digest(self.plan['risk_policy'])},
            'status': 'EXPERIMENTAL' if self.plan['case_kind'] == 'synthetic' or self.plan['risk_policy']['status'] != 'approved' else 'QUANTIFIED',
            'arithmetic': {'internal': 'exact rational from decimal strings', 'rounding': 'HALF_EVEN',
                           'rounding_boundary': 'base and contingency separately, per aggregated resource-use billing event'},
            'limits': {'max_nodes': 10000, 'max_months': 1200, 'max_billing_events': MAX_EVENTS, 'max_rational_bits': MAX_RATIONAL_BITS},
            'scenarios': {name: out for name, out in zip(SCENARIOS, outputs)},
            'pricing_applied': False, 'tax_applied': False, 'external_action_authorized': False}
        return {**payload, 'result_sha256': digest(payload)}


def quantify(plan, parallel=True):
    """Public API. Does not mutate input or persist files; raises PlanError on invalid input."""
    return UniversalEngine(plan).run(parallel=parallel)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input'); parser.add_argument('--output')
    parser.add_argument('--sequential', action='store_true', help='Use same scenario logic without a thread pool')
    args = parser.parse_args(argv)
    try:
        plan = load_json(Path(args.input).read_text(encoding='utf-8'))
        result = quantify(plan, parallel=not args.sequential)
        text = canonical(result) + '\n'
        if args.output:
            with Path(args.output).open('x', encoding='utf-8') as file: file.write(text)
        else: print(text, end='')
        return 0
    except (PlanError, OSError, RecursionError, ValueError) as exc:
        print(json.dumps({'status': 'BLOCKED', 'result': None, 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__': sys.exit(main())
