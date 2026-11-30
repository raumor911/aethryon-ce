"""Maintainer: materialize schemas and fixtures. Not needed to run calculations."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def obj(properties):
    return {'type':'object', 'properties':properties, 'required':list(properties), 'additionalProperties':False}
def arr(items, minimum=0): return {'type':'array','items':items,'minItems':minimum}
def text(): return {'type':'string','minLength':1}
def nullable_text(): return {'type':['string','null']}
def enum(*values): return {'type':'string','enum':list(values)}
def const(v): return {'const':v}
def write(path, value):
    (ROOT/path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def schema(name, value):
    write('schemas/'+name, {'$schema':'https://json-schema.org/draft/2020-12/schema',
                          'title':name, **value})
hash_type={'type':'string','pattern':'^[0-9a-f]{64}$'}
decimal={'type':'string','pattern':'^(0|[1-9][0-9]*)(\\.[0-9]+)?$'}
refs={**arr(text(),1),'uniqueItems':True}
review=obj({'dimension':enum('causal','mathematical','empirical','strategic'),
            'status':enum('pass','fail','pending','not_applicable'), 'reason':text(),
            'reviewer':text(),'independence':enum('self_review','independent','not_established')})
gate=obj({'id':text(),'status':enum('pass','fail','pending','not_applicable'), 'reason':text(),
          'affected_outputs':refs,'required_resolution':text()})
native_job={'type':'object','required':['schema_version','core_version','evidence_cutoff',
           'source_manifest_sha256','executor','evidence','tasks'],
           'properties':{'schema_version':const('1.0.0'),'core_version':const('0.1.0'),
              'evidence_cutoff':text(),'source_manifest_sha256':hash_type,'executor':{'type':'object'},
              'evidence':arr({'type':'object','required':['id','source_reference','source_group','causal_group','status'],
                  'properties':{'id':text(),'source_reference':text(),'source_group':text(),
                                'causal_group':text(),'status':enum('observed','estimated','unknown','disputed','not_applicable')}}),
              'tasks':arr({'type':'object','required':['id','op','args'],
                  'properties':{'id':text(),'op':text(),'args':{'type':'object'},'evidence_ids':arr(text())}},1)}}
request=obj({'schema_version':const('1.0.0'),'policy_version':const('AF-INTEROP-0.1.0'),
             'run_id':text(),'revision':{'type':'integer','minimum':1},
             'previous_result_sha256':{'type':['string','null'],'pattern':'^[0-9a-f]{64}$'},
             'project_id':text(),'case_kind':enum('live','synthetic'),
             'evidence_cutoff':text(),'executor':obj({'provider':nullable_text(),'model':nullable_text(),
                'model_version':nullable_text(),'interface':nullable_text(),'reasoning_mode':nullable_text()}),
             'aethryon_job':native_job,'sas_task_id':text(),
             'forgaryon_project':{'type':'object'},
             'forgaryon_evidence_timeline':arr(obj({'id':text(),'fact_date':nullable_text(),
                  'publication_date':nullable_text(),'available_at':nullable_text()}),1),
             'reviews':{**arr(review,4),'maxItems':4},'gates':arr(gate,1),
             'risk_reserve':obj({'mode':enum('preserve_native','documented_items'),
                 'items':arr(obj({'id':text(),'amount':decimal,'evidence_ids':refs,'reason':text()}))})})
schema('interop-request.schema.json', request)
binding=obj({'target':const('commercial.risk_fixed'),'method':const('sum_documented_amounts'),
             'currency':const('MXN'),'value':decimal,'items':request['properties']['risk_reserve']['properties']['items']})
plan=obj({'schema_version':const('1.0.0'),'policy_version':const('AF-INTEROP-0.1.0'),
          'project_id':text(),'request_sha256':hash_type,'oryon_level':{'type':['integer','null']},
          'review_depth':enum('standard','enhanced'),'field_bindings':arr(binding),
          'modules':arr(obj({'id':enum('M00','M01','M02','M02C','M03','M04','M05','M06','M07','M08'),
                            'depends_on':{**arr(text()),'uniqueItems':True},'status':const('planned')}),10),
          'omitted':arr(obj({'id':text(),'reason':text()})), 'external_action_authorized':const(False)})
schema('execution-plan.schema.json',plan)
result=obj({'bridge_version':const('0.1.0'),'policy_version':const('AF-INTEROP-0.1.0'),
            'schema_version':const('1.0.0'),'run_id':text(),'revision':{'type':'integer','minimum':1},
            'previous_result_sha256':request['properties']['previous_result_sha256'],
            'input_sha256':hash_type,'package_lock_sha256':hash_type,
            'runtime':obj({'implementation':text(),'python':text()}),'case_kind':enum('live','synthetic'),
            'state':enum('BLOCKED','WAITING_DATA','REVIEW','READY_INTERNAL'), 'reasons':arr(text()),
            'aethryon':{'type':'object'},'execution_plan':plan,'forgaryon_project_sha256':hash_type,
            'forgaryon':{'type':['object','null']},'report_handoff':{'type':'object'},
            'external_action_authorized':const(False),'result_sha256':hash_type})
schema('interop-result.schema.json',result)
args=obj({'request_json':{'type':'string','minLength':2,'maxLength':2097152}})
schema('tool-arguments.schema.json',args)
write('tool-definition.json',{'type':'function','name':'framework_interop_execute',
      'description':'Validate and execute frozen AETHRYON–FORGARYON request locally. JSON string must conform to interop-request.schema.json. No external actions.',
      'strict':True,'parameters':args})
write('model-profiles.json',{'version':'0.1.0','network_client_implemented':False,
      'design':{'model_id':None,'required_capabilities':['architecture','code','contract_review'],
                'selection':'Evaluate strongest available candidate; record exact identifier and supported reasoning settings'},
      'runtime':{'model_id':None,'required_capabilities':['function_calling','structured_arguments'],
                 'selection':'Choose lowest measured cost/latency passing frozen evals; no claim of universal model ranking'},
      'escalate_on':['contract_error','contradiction','unknown_critical_input','tool_failure'],
      'prohibit':['invented credentials','LLM arithmetic replacing Python','automatic purchase or quote sending']})

if __name__=='__main__': print('Schemas and tool contract generated')
