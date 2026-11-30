"""Reproducible fixtures and an explicitly bounded migration of the el cliente histórico replay."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from forgaryon._quantification_v1.core_engine import digest

ROOT=Path(__file__).resolve().parent
def write(path,value):
    (ROOT/path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def h(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def signature(r):return {k:r[k] for k in ('kind','modality','subtype','unit')}
NOW='2026-10-29T06:30:00Z'
CUT='2026-10-29T06:40:00Z'

def profile(domain,scope_id,resources,history,parameters,level='synthetic'):
    fields={'it':'stack_id','construction':'construction_system','modular':'module_system','business':'business_model_id'}
    rules=list({json.dumps(signature(r),sort_keys=True):signature(r) for r in resources}.values())
    return {'schema_version':'1.0.0','profile_id':'CAL-'+scope_id,'version':'1.0.0','supersedes':None,
        'domain':domain,'validation_level':level,'created_at':NOW,'valid_from':NOW,
        'valid_until':'2027-10-29T06:30:00Z','scope':{'scope_id':scope_id,'region':'MX-CDMX',
            'currency':'MXN',fields[domain]:scope_id,'resource_rules':rules},'history':history,
        'fit':{'method':'Declared synthetic arithmetic fixture' if level=='synthetic' else 'H01 indirect/direct exact ratio; other rows are within-project checks',
            'training_project_ids':list(dict.fromkeys(x['independent_project_id'] for x in history)),
            'validation_project_ids':[], 'independent_project_count':len({x['independent_project_id'] for x in history})},
        'parameters':parameters,'commercial_line_rules':[],
        'limitations':['No independent predictive validation; no universal 5% guarantee.',
            'Synthetic factors are examples, not measured RAUVIA productivity.' if level=='synthetic' else
            'Commercial replay only; direct costs are copied from the same quote, without resource recipes or actual costs.']}

def context(p,bindings,mode='synthetic'):
    return {'schema_version':'1.0.0','domain':p['domain'],'mode':mode,'scope_id':p['scope']['scope_id'],
            'profile_sha256':digest(p),'profile':p,'bindings':bindings}

def make():
    spec=importlib.util.spec_from_file_location('upstream_fixtures',ROOT/'upstream/universal_v0_2_0/examples_factory.py')
    factories=importlib.util.module_from_spec(spec);spec.loader.exec_module(factories)
    fixture={'purpose':'Arithmetic fixture only; 20% lower productivity, not an observation',
             'baseline_rate':'10','calibrated_rate':'8'}
    write('evidence/synthetic_fixture.json',fixture)
    history=[{'id':'SYNTH-01','source_reference':'evidence/synthetic_fixture.json',
        'content_sha256':h('evidence/synthetic_fixture.json'),'hash_basis':'synthetic_fixture_bytes',
        'locator':'Entire declared fixture','event_at':'2026-10-28T12:00:00Z',
        'available_at':'2026-10-28T12:00:00Z','record_kind':'synthetic','independent_project_id':'SYNTHETIC-ONE'}]
    for domain,factory,target,rid,operation in [
        ('it',factories.technical_plan,'UX-HOURS','UX','productivity'),
        ('modular',factories.modular_plan,'ASSEMBLY-H','ASSEMBLY','productivity'),
        ('construction',factories.construction_plan,'CONCRETE-Q','CONCRETE','consumption'),
        ('business',factories.business_plan,'VALIDATION-HOURS','VALIDATION','productivity')]:
        plan=factory();plan['schema_version']='FORGARYON-UQ-3.0.0';plan['evidence_cutoff']=CUT
        unit=next(v['unit'] for v in plan['variables'] if v['id']==target)
        param={'id':'P-01','operation':operation,'input_unit':unit,'output_unit':unit,
               'historical_reference_ids':['SYNTH-01'],'rationale':'Declared illustrative adjustment; requires measured evidence before live use.'}
        if operation=='productivity':param.update(baseline_rate='10',calibrated_rate='8',rate_unit='work_unit/hour')
        else:param.update(standard_rate='1',context_rate='1.1',rate_unit=unit+'/work_unit')
        p=profile(domain,'DEMO-'+domain.upper(),plan['resources'],copy.deepcopy(history),[param])
        plan['calibration_scope_id']=p['scope']['scope_id']
        plan['calibration_context']=context(p,[{'parameter_id':'P-01','target_kind':'variable','target_id':target,'resource_ids':[rid]}])
        write('examples/'+domain+'_calibrated.json',plan)
        if domain=='it':write('calibration_profile_example.json',plan['calibration_context'])
    report=json.loads((ROOT/'upstream/forgaryon_os_v2_3_1/calibration/calibration_report.json').read_text())
    history=[{'id':'OMAR-QUOTE-20260716-P1',
        'source_reference':report['source'],'content_sha256':h('evidence/omar_original.pdf'),
        'hash_basis':'original_bytes','locator':'Page 1, DESGLOSE DE COSTOS, Spanish line breakdown',
        'event_at':'2026-07-16T00:00:00Z','available_at':'2026-07-17T18:47:49Z',
        'record_kind':'historical_quote','independent_project_id':'OMAR-COFFEE-B-20260716'}]
    parameters=[];bindings=[]
    for identifier,field,numerator,denominator in [('I','indirect_rate','130.20','2641.47'),
        ('F','finance_rate','1.5','100'),('U','profit_rate','20','100'),
        ('C','commission_rate','4','100'),('T','vat','16','100')]:
        parameters.append({'id':identifier,'operation':'commercial_rate','input_unit':'1','output_unit':'1',
            'historical_reference_ids':['OMAR-QUOTE-20260716-P1'],
            'rationale':'H01 printed indirect/direct ratio' if identifier=='I' else 'Historical quote printed rate; not a current tax or commercial policy assertion',
            'numerator':numerator,'denominator':denominator})
        bindings.append({'parameter_id':identifier,'target_kind':'commercial_field','target_id':field,'resource_ids':[]})
    descriptor={'kind':'consumable','modality':'physical','subtype':'physical_consumable','unit':'MXN'}
    p=profile('modular','OMAR-10FT-DOUBLE-WINDOW-ROOFTOP',[descriptor],history,parameters,'quote_replay')
    p['version']='1.1.0';p['supersedes']='FORGARYON-OS-2.1-COMMERCIAL-REPLAY'
    p['commercial_line_rules']=[{'line_id':r['id'],'indirect_eligible':r['charges_apply'],
        'finance_eligible':r['charges_apply'],'profit_eligible':r['charges_apply'],'profit_rate_parameter_id':'U'} for r in report['line_comparison']]
    p['limitations'] += ['n=1 project; Spanish and English pages are not independent projects.',
        'Date-only quote date normalized to 00:00Z, not an observed signing time.',
        'Container, loading and transport exclusions apply only to this historical scope.',
        'Current CE policy of 40% markup on full production cost is preserved outside replay; no historical 20% transfer.',
        'The historical validity window permits replay, not reuse of July prices as current prices.']
    c=context(p,bindings,'historical_reproduction');write('examples/omar_calibration_context.json',c)
    request={'schema_version':'FORGARYON-HISTORICAL-1.0.0','domain':'modular','scope_id':c['scope_id'],
        'currency':'MXN','evidence_cutoff':CUT,'calibration_context':c,
        'direct_lines':[{'id':r['id'],'direct':r['direct'],'reference_sale_net':r['source_sale_net']} for r in report['line_comparison']]}
    write('examples/omar_replay_input.json',request)
    schema=json.loads((ROOT/'execution-plan.schema.json').read_text())
    from build_calibration_schema import obj,ref,arr,const
    legacy={'$schema':schema['$schema'],'$id':'urn:forgaryon:historical-replay:1.0.0','$defs':schema['$defs'],
        **obj({'schema_version':const('FORGARYON-HISTORICAL-1.0.0'),'domain':const('modular'),
            'scope_id':ref('identifier'),'currency':const('MXN'),'evidence_cutoff':ref('timestamp'),
            'calibration_context':ref('calibration_context'),
            'direct_lines':arr(obj({'id':ref('identifier'),'direct':ref('cal_decimal'),
                                   'reference_sale_net':ref('cal_decimal')}),1)})}
    write('historical-replay.schema.json',legacy)

if __name__=='__main__':make()
