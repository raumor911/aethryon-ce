"""Build closed Draft 2020-12 contracts; only the frozen validator's supported subset."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def obj(props):
    return {'type': 'object', 'properties': props, 'required': list(props), 'additionalProperties': False}
def ref(name): return {'$ref': '#/$defs/' + name}
def arr(item, minimum=0, maximum=10000):
    return {'type': 'array', 'items': item, 'minItems': minimum, 'maxItems': maximum}
def enum(*values): return {'type': 'string', 'enum': list(values)}
def text(): return {'type': 'string', 'minLength': 1, 'maxLength': 4096}
def const(value): return {'const': value}
def ids(minimum=0): return {**arr(ref('identifier'), minimum), 'uniqueItems': True}

def build():
    s = json.loads((ROOT/'upstream/universal_v0_2_0/execution-plan.schema.json').read_text())
    s['$id'] = 'urn:forgaryon:universal:execution-plan:3.0.0'
    s['title'] = 'FORGARYON Universal — contextual calibration contract 3.0.0'
    s['description'] = 'Calibration required, including explicit synthetic mode. Cross-references, domain/resource compatibility, trust, units, chronology and application coverage are additionally enforced before arithmetic.'
    s['properties']['schema_version'] = const('FORGARYON-UQ-3.0.0')
    d = s['$defs']
    d['cal_decimal'] = {'type':'string', 'maxLength':80, 'pattern':r'^(0|[1-9][0-9]{0,29})(\.[0-9]{1,40})?$'}
    d['sha256'] = {'type':'string', 'pattern':'^[a-f0-9]{64}$'}
    d['resource_rule'] = obj({'kind':enum('consumable','human_time','fixed_asset'),
        'modality':enum('physical','digital','human'), 'subtype':text(), 'unit':text()})
    d['history_record'] = obj({'id':ref('identifier'), 'source_reference':text(),
        'content_sha256':ref('sha256'), 'hash_basis':enum('original_bytes','synthetic_fixture_bytes'),
        'locator':text(), 'event_at':ref('timestamp'), 'available_at':ref('timestamp'),
        'record_kind':enum('historical_quote','actual_cost','synthetic'), 'independent_project_id':ref('identifier')})
    common = {'id':ref('identifier'), 'input_unit':text(), 'output_unit':text(),
        'historical_reference_ids':ids(1), 'rationale':text()}
    d['calibration_parameter'] = {'oneOf':[
        obj({**common, 'operation':const('multiply'), 'factor':ref('cal_decimal')}),
        obj({**common, 'operation':const('productivity'), 'baseline_rate':ref('cal_decimal'),
             'calibrated_rate':ref('cal_decimal'), 'rate_unit':text()}),
        obj({**common, 'operation':const('consumption'), 'standard_rate':ref('cal_decimal'),
             'context_rate':ref('cal_decimal'), 'rate_unit':text()}),
        obj({**common, 'operation':const('commercial_rate'), 'numerator':ref('cal_decimal'),
             'denominator':ref('cal_decimal')})]}
    d['calibration_binding'] = {'oneOf':[
        obj({'parameter_id':ref('identifier'), 'target_kind':const('variable'),
             'target_id':ref('identifier'), 'resource_ids':ids(1)}),
        obj({'parameter_id':ref('identifier'), 'target_kind':const('task_duration'),
             'target_id':ref('identifier'), 'resource_ids':ids(1)}),
        obj({'parameter_id':ref('identifier'), 'target_kind':const('commercial_field'),
             'target_id':enum('indirect_rate','finance_rate','profit_rate','commission_rate','vat'),
             'resource_ids':ids()})]}
    d['commercial_line_rule'] = obj({'line_id':ref('identifier'), 'indirect_eligible':{'type':'boolean'},
        'finance_eligible':{'type':'boolean'}, 'profit_eligible':{'type':'boolean'},
        'profit_rate_parameter_id':ref('identifier')})
    domains = {'construction':'construction_system', 'modular':'module_system',
               'it':'stack_id', 'business':'business_model_id'}
    for domain, field in domains.items():
        d['profile_'+domain] = obj({'schema_version':const('1.0.0'), 'profile_id':ref('identifier'),
            'version':{'type':'string','pattern':r'^[0-9]+\.[0-9]+\.[0-9]+$'},
            'supersedes':{'type':['string','null']}, 'domain':const(domain),
            'validation_level':enum('synthetic','quote_replay','independent_cost_validation'),
            'created_at':ref('timestamp'), 'valid_from':ref('timestamp'), 'valid_until':ref('timestamp'),
            'scope':obj({'scope_id':ref('identifier'), 'region':text(), 'currency':{'type':'string','pattern':'^[A-Z]{3}$'},
                         field:text(), 'resource_rules':arr(ref('resource_rule'),1)}),
            'history':arr(ref('history_record'),1),
            'fit':obj({'method':text(), 'training_project_ids':ids(1), 'validation_project_ids':ids(),
                       'independent_project_count':{'type':'integer','minimum':1,'maximum':1000000}}),
            'parameters':arr(ref('calibration_parameter'),1),
            'commercial_line_rules':arr(ref('commercial_line_rule')),
            'limitations':{**arr(text(),1), 'uniqueItems':True}})
        d['context_'+domain] = obj({'schema_version':const('1.0.0'), 'domain':const(domain),
            'mode':enum('synthetic','historical_reproduction','estimate'), 'scope_id':ref('identifier'),
            'profile_sha256':ref('sha256'), 'profile':ref('profile_'+domain),
            'bindings':arr(ref('calibration_binding'),1)})
    d['calibration_context'] = {'oneOf':[ref('context_'+x) for x in domains]}
    s['properties']['calibration_context'] = ref('calibration_context')
    s['properties']['calibration_scope_id'] = ref('identifier')
    s['required'].append('calibration_context')
    s['required'].append('calibration_scope_id')
    s['oneOf'] = [{'properties':{'calibration_context':{'properties':{'domain':const(x)}},
        'deployment_plan':{'properties':{'domain':const(x)}}}} for x in domains]
    (ROOT/'execution-plan.schema.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
    context = {'$schema':s['$schema'], '$id':'urn:forgaryon:calibration-context:1.0.0',
               '$defs':copy.deepcopy(d), '$ref':'#/$defs/calibration_context'}
    (ROOT/'calibration-context.schema.json').write_text(json.dumps(context,ensure_ascii=False,indent=2)+'\n')
    return s

if __name__ == '__main__': build()
