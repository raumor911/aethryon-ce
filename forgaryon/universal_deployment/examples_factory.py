"""Synthetic cross-domain fixtures. No real deployment or market price implied."""
import copy
import json
from pathlib import Path
from forgaryon._quantification_v1.examples_factory import software_plan,skeleton,variable,resource,use,assembly

def task(identifier,phase,action,input_id,output_id,params,nodes=(),duration='1',kind='work',deps=()):
    return {'id':identifier,'name':identifier,'phase_id':phase,'execution_kind':kind,'duration_hours':duration,
        'depends_on':list(deps),'action':{'kind':action,'parameters':{'input_artifact_id':input_id,'output_artifact_id':output_id,**params}},
        'quantified_node_ids':list(nodes),'cost_treatment':'quantified' if nodes else 'no_incremental_cost',
        'cost_rationale':'Owns the linked financial packages over their complete horizon' if nodes else
                         'Synthetic assumption: work included in existing quantified packages; no incremental charge'}

def deploy_plan(domain,roles,tasks,artifacts):
    return {'schema_version':'1.0.0','domain':domain,'template_version':'1.0.0',
        'external_artifacts':[{'id':i,'kind':kind,'reference':reference,'evidence_ids':['E-SYNTH']} for i,kind,reference in artifacts],
        'phases':[{'id':r,'role':r,'depends_on':[]} for r in roles],'tasks':tasks,'external_actions_enabled':False}

def software_v2():
    p=software_plan();p['schema_version']='FORGARYON-UQ-2.0.0'
    for r in p['resources']:
        r['modality']='human' if r['kind']=='human_time' else 'digital'
        r['subtype']={'UX':'software_development','BACKEND':'software_development','API':'tokens',
                      'SERVER':'infrastructure','LICENSE':'license'}[r['id']]
    return p

def technical_plan():
    p=software_v2();p['project_id']='RAUVIA-WEB-TECHNICAL-DEMO'
    tasks=[task('BUILD','build','digital.build','SOURCE','RELEASE',
                {'project_ref':'rauvia-web-demo','build_profile':'static_web'},['BUILD-UX','BUILD-BE'],'80'),
           task('DEPLOY','deploy','digital.deploy','RELEASE','PREVIEW',
                {'project_ref':'rauvia-web-demo','provider':'vercel','environment':'preview'},
                ['RUN-API','RUN-SERVER','RUN-LICENSE'],'1'),
           task('VERIFY','verify','digital.verify','PREVIEW','VERIFICATION',
                {'checks':['http_200','tls','smoke'],'acceptance_criteria_ref':'fixture://rauvia-web/acceptance-v1'},duration='2')]
    p['deployment_plan']=deploy_plan('it',['build','deploy','verify'],tasks,
                                    [('SOURCE','source','fixture://rauvia-web/source-v1')])
    return p

def business_plan():
    p=software_v2();p['project_id']='RAUVIA-WEB-SAAS-BUSINESS-DEMO'
    p['variables'] += [variable('VALIDATION-HOURS','hour',10,20,30),variable('VALIDATION-PRICE','MXN',400)]
    r=resource('VALIDATION','human_time','hour','VALIDATION-PRICE');r.update(modality='human',subtype='consulting')
    p['resources'].append(r);p['nodes'].append(use('VALIDATION-COST','VALIDATION','VALIDATION-HOURS'))
    next(n for n in p['nodes'] if n['id']=='PROJECT')['children'].append({'node_id':'VALIDATION-COST','multiplier_variable_id':'ONE'})
    tasks=[task('VALIDATE','validation','business.validate','BRIEF','VALIDATED',
        {'hypothesis_ref':'fixture://rauvia-web/problem-hypothesis','acceptance_criteria_ref':'fixture://rauvia-web/validation-criteria'},['VALIDATION-COST'],'20'),
        task('SETUP','setup','business.setup','VALIDATED','CONFIG',{'service_ref':'rauvia-web-saas-demo','operating_model_ref':'fixture://rauvia-web/operating-model'},duration='4'),
        task('BUILD','setup','digital.build','SOURCE','RELEASE',{'project_ref':'rauvia-web-saas-demo','build_profile':'web_service'},
             ['BUILD-UX','BUILD-BE'],'80',deps=['SETUP']),
        task('DEPLOY','launch','digital.deploy','RELEASE','PREVIEW',{'project_ref':'rauvia-web-saas-demo','provider':'vercel','environment':'preview'}),
        task('VERIFY','launch','digital.verify','PREVIEW','VERIFIED',{'checks':['http_200','smoke'],'acceptance_criteria_ref':'fixture://saas/acceptance'},duration='2',deps=['DEPLOY']),
        task('LAUNCH','launch','business.launch','VERIFIED','LAUNCHED',{'service_ref':'rauvia-web-saas-demo','launch_checklist_ref':'fixture://saas/launch-checklist'},deps=['VERIFY']),
        task('OPERATE','operations','business.operate','LAUNCHED','RUNNING',{'service_ref':'rauvia-web-saas-demo','runbook_ref':'fixture://saas/runbook'},
             ['RUN-API','RUN-SERVER','RUN-LICENSE'],'0','recurring_operation')]
    p['deployment_plan']=deploy_plan('business',['validation','setup','launch','operations'],tasks,
        [('BRIEF','business_brief','fixture://saas/brief'),('SOURCE','source','fixture://saas/source-v1')])
    return p

def modular_plan():
    p=skeleton('MODULAR-ENGINEERING-DEMO');p['schema_version']='FORGARYON-UQ-2.0.0'
    p['horizon']['months']=3
    p['variables']=[variable('ONE','1',1),variable('MODULE-Q','module',2,2,3),variable('MODULE-PRICE','MXN',45000,50000,60000),
        variable('TRIP-Q','trip',1),variable('TRIP-PRICE','MXN',12000),variable('ASSEMBLY-H','hour',40,60,90),
        variable('ASSEMBLY-PRICE','MXN',300),variable('CHECK-H','hour',8,12,16),variable('CHECK-PRICE','MXN',500)]
    p['resources']=[resource('MODULE','fixed_asset','module','MODULE-PRICE',name='Prefabricated module incl. factory package'),
        resource('TRANSPORT','consumable','trip','TRIP-PRICE'),resource('ASSEMBLY','human_time','hour','ASSEMBLY-PRICE'),
        resource('CHECK','human_time','hour','CHECK-PRICE')]
    axes={'MODULE':('physical','prefabricated_module'),'TRANSPORT':('physical','physical_consumable'),
          'ASSEMBLY':('human','labor'),'CHECK':('human','consulting')}
    for r in p['resources']:r['modality'],r['subtype']=axes[r['id']]
    p['nodes']=[assembly('PROJECT',[(nid,'ONE') for nid in ('FACTORY-COST','LOGISTICS-COST','ASSEMBLY-COST','CHECK-COST')]),
        use('FACTORY-COST','MODULE','MODULE-Q'),use('LOGISTICS-COST','TRANSPORT','TRIP-Q',risks=['R-LOG']),
        use('ASSEMBLY-COST','ASSEMBLY','ASSEMBLY-H',risks=['R-URBAN']),use('CHECK-COST','CHECK','CHECK-H')]
    p['risk_policy']['dimensions']=[{'id':'logistical','rates':{'BAJO':'0.02','MEDIO':'0.05','ALTO':'0.10'}},
                                     {'id':'urban','rates':{'BAJO':'0.02','MEDIO':'0.05','ALTO':'0.10'}}]
    p['risk_variables']=[{'id':rid,'dimension_id':dim,'level':level,'source_framework':'AETHRYON',
        'source_run_id':'SYNTHETIC-AETHRYON-MODULAR','evidence_ids':['E-SYNTH']}
        for rid,dim,level in [('R-LOG','logistical','ALTO'),('R-URBAN','urban','MEDIO')]]
    p['evidence'][0]['assumptions'] += ['Illustrative transport package assumes capacity up to three modules; no real route, lifting study or permit is certified']
    common={'module_resource_id':'MODULE','quantity_variable_id':'MODULE-Q'}
    tasks=[task('PREFAB','prefabrication','modular.prefabricate','DESIGN','BATCH',{**common,'workshop_ref':'fixture://factory-A'},['FACTORY-COST'],'80'),
        task('TRANSPORT','logistics','modular.transport','BATCH','DELIVERED',{**common,'origin_ref':'fixture://factory-A',
             'destination_ref':'fixture://site-B','transport_plan_ref':'fixture://transport-plan-v1'},['LOGISTICS-COST'],'8'),
        task('ASSEMBLE','site_assembly','modular.assemble','DELIVERED','ASSEMBLED',{**common,'site_ref':'fixture://site-B',
             'assembly_method_ref':'fixture://assembly-method-v1'},['ASSEMBLY-COST'],'24'),
        task('COMMISSION','commissioning','modular.commission','ASSEMBLED','ACCEPTED',{'site_ref':'fixture://site-B',
             'acceptance_criteria_ref':'fixture://modular-acceptance'},['CHECK-COST'],'4')]
    p['deployment_plan']=deploy_plan('modular',['prefabrication','logistics','site_assembly','commissioning'],tasks,
        [('DESIGN','design','fixture://modular/concept-design-v1')])
    return p

def construction_plan():
    p=modular_plan();p['project_id']='CIVIL-WORKS-DEMO';d=p['deployment_plan'];d['domain']='construction'
    d['phases']=[{'id':r,'role':r,'depends_on':[]} for r in ('planning','procurement','site_preparation','civil_works','inspection','handover')]
    d['external_artifacts']=[{'id':'REQUIREMENTS','kind':'requirements','reference':'fixture://civil/requirements','evidence_ids':['E-SYNTH']}]
    d['tasks']=[task('DESIGN','planning','engineering.design','REQUIREMENTS','DESIGN',{'design_ref':'fixture://civil/design','discipline':'civil'}),
        task('PROCURE','procurement','resource.procure','DESIGN','ORDER',{'resource_id':'MODULE','quantity_variable_id':'MODULE-Q','destination_ref':'fixture://site'}),
        task('PREPARE','site_preparation','construction.prepare_site','DESIGN','SITE-READY',{'site_ref':'fixture://site','method_statement_ref':'fixture://civil/preparation-method'}),
        task('CONSTRUCT','civil_works','construction.execute','SITE-READY','CONSTRUCTED',
        {'site_ref':'fixture://site','work_package_ref':'fixture://civil-package'},
        ['FACTORY-COST','LOGISTICS-COST','ASSEMBLY-COST'],'80'),
        task('INSPECT','inspection','construction.inspect','CONSTRUCTED','INSPECTED',
             {'site_ref':'fixture://site','acceptance_criteria_ref':'fixture://civil-acceptance'},['CHECK-COST'],'4'),
        task('HANDOVER','handover','construction.inspect','INSPECTED','HANDED-OVER',
             {'site_ref':'fixture://site','acceptance_criteria_ref':'fixture://handover-checklist'},duration='1')]
    # The same physical arithmetic also supports a traditional concrete package.
    mapping={'MODULE':'CONCRETE','MODULE-Q':'CONCRETE-Q','MODULE-PRICE':'CONCRETE-PRICE','FACTORY-COST':'MATERIAL-COST'}
    def rename(x):
        if isinstance(x,dict):return {k:rename(v) for k,v in x.items()}
        if isinstance(x,list):return [rename(v) for v in x]
        return mapping.get(x,x) if isinstance(x,str) else x
    p=rename(p)
    concrete=next(r for r in p['resources'] if r['id']=='CONCRETE')
    concrete.update(kind='consumable',modality='physical',subtype='material',unit='m3',name='Concrete for traditional civil works')
    q=next(v for v in p['variables'] if v['id']=='CONCRETE-Q');q['unit']='m3'
    q['values']={'optimistic':'8','base':'10','stress':'12'}
    price=next(v for v in p['variables'] if v['id']=='CONCRETE-PRICE')
    price['values']={'optimistic':'4500','base':'5000','stress':'6000'}
    return p

if __name__=='__main__':
    r=Path(__file__).resolve().parent
    for name,p in [('examples/modular_project.json',modular_plan()),('examples/saas_business.json',business_plan()),
                   ('examples/civil_works.json',construction_plan()),
                   ('deployment_example.json',technical_plan())]:
        (r/name).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Modular, SaaS/business and technical deployment examples written')
