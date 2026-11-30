"""Maintainer: closed domain-typed deployment contract atop frozen financial v1."""
import copy
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def obj(p):return {'type':'object','properties':p,'required':list(p),'additionalProperties':False}
def ref(x):return {'$ref':'#/$defs/'+x}
def arr(x,n=0,m=10000):return {'type':'array','items':x,'minItems':n,'maxItems':m}
def enum(*x):return {'type':'string','enum':list(x)}
def const(x):return {'const':x}
def text():return {'type':'string','minLength':1,'maxLength':4096}
ids={**arr(ref('identifier')),'uniqueItems':True}
s=json.loads((ROOT/'forgaryon/_quantification_v1/execution-plan.schema.json').read_text())
s['$id']='urn:forgaryon:universal:execution-plan:2.0.0'
s['title']='FORGARYON Universal Quantification and Deployment — 2.0.0'
s['properties']['schema_version']=const('FORGARYON-UQ-2.0.0')
base=s['$defs']['resource']['properties']
variants=[]
for kind,modality,subtypes in [
 ('consumable','physical',('material','physical_consumable')),
 ('consumable','digital',('tokens','digital_consumable')),
 ('human_time','human',('labor','consulting','software_development')),
 ('fixed_asset','physical',('prefabricated_module','equipment')),
 ('fixed_asset','digital',('license','infrastructure'))]:
 p=copy.deepcopy(base);p.update(kind=const(kind),modality=const(modality),subtype=enum(*subtypes));variants.append(obj(p))
s['$defs']['resource']={'oneOf':variants}
actions=[]
def action(kind,extra):
 actions.append(obj({'kind':const(kind),'parameters':obj({'input_artifact_id':ref('identifier'),
                   'output_artifact_id':ref('identifier'),**extra})}))
action('engineering.design',{'design_ref':text(),'discipline':enum('civil','modular')})
action('resource.procure',{'resource_id':ref('identifier'),'quantity_variable_id':ref('identifier'),'destination_ref':text()})
action('construction.prepare_site',{'site_ref':text(),'method_statement_ref':text()})
action('construction.execute',{'site_ref':text(),'work_package_ref':text()})
action('construction.inspect',{'site_ref':text(),'acceptance_criteria_ref':text()})
action('modular.prefabricate',{'module_resource_id':ref('identifier'),'quantity_variable_id':ref('identifier'),'workshop_ref':text()})
action('modular.transport',{'module_resource_id':ref('identifier'),'quantity_variable_id':ref('identifier'),
                          'origin_ref':text(),'destination_ref':text(),'transport_plan_ref':text()})
action('modular.assemble',{'module_resource_id':ref('identifier'),'quantity_variable_id':ref('identifier'),
                         'site_ref':text(),'assembly_method_ref':text()})
action('modular.commission',{'site_ref':text(),'acceptance_criteria_ref':text()})
action('business.validate',{'hypothesis_ref':text(),'acceptance_criteria_ref':text()})
action('business.setup',{'service_ref':text(),'operating_model_ref':text()})
action('business.launch',{'service_ref':text(),'launch_checklist_ref':text()})
action('business.operate',{'service_ref':text(),'runbook_ref':text()})
action('digital.build',{'project_ref':text(),'build_profile':enum('static_web','web_service')})
action('digital.deploy',{'project_ref':text(),'provider':enum('vercel','hostinger','generic'),
                         'environment':enum('preview','production')})
action('digital.verify',{'checks':{**arr(enum('http_200','tls','smoke','asset_integrity'),1,4),'uniqueItems':True},
                         'acceptance_criteria_ref':text()})
s['$defs']['deployment_action']={'oneOf':actions}
s['$defs']['deployment_task']=obj({'id':ref('identifier'),'name':text(),'phase_id':ref('identifier'),
 'execution_kind':enum('work','milestone','recurring_operation'),'duration_hours':ref('decimal'),
 'depends_on':ids,'action':ref('deployment_action'),'quantified_node_ids':ids,
 'cost_treatment':enum('quantified','no_incremental_cost'),'cost_rationale':text()})
s['$defs']['external_artifact']=obj({'id':ref('identifier'),'kind':enum('requirements','source','business_brief','design'),
                                    'reference':text(),'evidence_ids':{**arr(ref('identifier'),1),'uniqueItems':True}})
roles={
 'construction':['planning','procurement','site_preparation','civil_works','inspection','handover'],
 'modular':['design','prefabrication','logistics','site_assembly','commissioning'],
 'business':['validation','setup','launch','operations'],
 'it':['build','deploy','verify']}
deployment=[]
for domain,phase_roles in roles.items():
 deployment.append(obj({'schema_version':const('1.0.0'),'domain':const(domain),
  'template_version':const('1.0.0'),
  'external_artifacts':arr(ref('external_artifact'),1,1000),
  'phases':arr(obj({'id':ref('identifier'),'role':enum(*phase_roles),'depends_on':ids}),1,100),
  'tasks':arr(ref('deployment_task'),1,10000),'external_actions_enabled':const(False)}))
s['$defs']['deployment_plan']={'oneOf':deployment}
s['properties']['deployment_plan']=ref('deployment_plan');s['required'].append('deployment_plan')
s['description']='Universal resource axes, financial assembly DAG and domain-typed operational DAG. The engine validates references, artifact types, budgets and cycles.'
(ROOT/'execution-plan.schema.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Universal schema 2.0.0 generated')
