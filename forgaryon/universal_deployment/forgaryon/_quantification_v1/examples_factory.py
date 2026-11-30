"""Synthetic example constructors. All rates/prices are illustrative, not quotes."""
import copy
import json
from pathlib import Path

def variable(identifier, unit, low, base=None, high=None):
    return {'id':identifier,'unit':unit,'values':dict(zip(('optimistic','base','stress'),
            (str(low),str(base if base is not None else low),str(high if high is not None else low)))),
            'evidence_ids':['E-SYNTH']}

def resource(identifier, kind, unit, price, basis='1', name=None):
    return {'id':identifier,'name':name or identifier,'kind':kind,'unit':unit,
            'price_variable_id':price,'price_basis_quantity':basis,'evidence_ids':['E-SYNTH']}

def use(identifier, resource_id, quantity, cls='capex', schedule=None, risks=()):
    return {'id':identifier,'kind':'resource_use','name':identifier,'resource_id':resource_id,
            'quantity_variable_id':quantity,'cost_class':cls,
            'schedule':schedule or {'kind':'one_time','month':0},'risk_ids':list(risks),'evidence_ids':['E-SYNTH']}

def assembly(identifier, children):
    return {'id':identifier,'kind':'assembly','name':identifier,
            'children':[{'node_id':node,'multiplier_variable_id':mult} for node,mult in children],
            'evidence_ids':['E-SYNTH']}

def skeleton(project='SYNTHETIC-SOFTWARE'):
    stamp='2026-10-28T12:00:00Z'
    return {'schema_version':'FORGARYON-UQ-1.0.0','project_id':project,'revision':1,'case_kind':'synthetic',
        'currency':'MXN','minor_unit_digits':2,'horizon':{'start_date':'2026-11-01','months':13},
        'evidence_cutoff':'2026-10-29T00:00:00Z',
        'evidence':[{'id':'E-SYNTH','source_reference':'Synthetic arithmetic fixture; not market data',
            'source_group':'SYNTHETIC','causal_group':'SYNTHETIC','fact_date':stamp,
            'publication_date':stamp,'available_at':stamp,'status':'estimated',
            'method':'Declared synthetic case for reproducibility testing',
            'assumptions':['All prices, qualitative risks and rates are illustrative and uncalibrated']}],
        'variables':[],'resources':[],'nodes':[],'root_node_id':'PROJECT',
        'risk_policy':{'id':'DEMO-CONTINGENCY','version':'0.1.0','status':'illustrative',
            'method':'additive_capped','cap_rate':'0.25',
            'dimensions':[{'id':'technological','rates':{'BAJO':'0.02','MEDIO':'0.05','ALTO':'0.10'}},
                          {'id':'operational','rates':{'BAJO':'0.02','MEDIO':'0.05','ALTO':'0.10'}}],
            'evidence_ids':['E-SYNTH'],
            'rationale':'Illustrative caller-supplied contingency policy. Not a success probability, learned calibration or commercial markup.'},
        'risk_variables':[]}

def software_plan():
    p=skeleton()
    p['variables']=[variable('ONE','1',1),variable('MODULE-COUNT','1',2),
        variable('UX-HOURS','hour',8,10,12),variable('BE-HOURS','hour',20,30,45),
        variable('TOKENS','token',1000000,2000000,4000000),variable('SERVER-Q','server',1),
        variable('LICENSE-Q','license',1),variable('UX-PRICE','MXN',500),
        variable('BE-PRICE','MXN',600),variable('TOKEN-PRICE','MXN',50),
        variable('SERVER-PRICE','MXN',1000),variable('LICENSE-PRICE','MXN',1200)]
    p['resources']=[resource('UX','human_time','hour','UX-PRICE'),
        resource('BACKEND','human_time','hour','BE-PRICE'),
        resource('API','consumable','token','TOKEN-PRICE','1000000'),
        resource('SERVER','fixed_asset','server','SERVER-PRICE'),
        resource('LICENSE','fixed_asset','license','LICENSE-PRICE')]
    monthly={'kind':'recurring','start_month':0,'end_month_exclusive':13,'interval_months':1}
    annual={**monthly,'interval_months':12}
    p['nodes']=[assembly('PROJECT',[('MODULE','MODULE-COUNT'),('OPERATIONS','ONE')]),
        assembly('MODULE',[('BUILD-UX','ONE'),('BUILD-BE','ONE')]),
        assembly('OPERATIONS',[('RUN-API','ONE'),('RUN-SERVER','ONE'),('RUN-LICENSE','ONE')]),
        use('BUILD-UX','UX','UX-HOURS',risks=['R-TECH']),use('BUILD-BE','BACKEND','BE-HOURS',risks=['R-TECH']),
        use('RUN-API','API','TOKENS','opex',monthly),
        use('RUN-SERVER','SERVER','SERVER-Q','opex',monthly,['R-OPS']),
        use('RUN-LICENSE','LICENSE','LICENSE-Q','opex',annual)]
    p['risk_variables']=[{'id':rid,'dimension_id':dim,'level':level,'source_framework':'AETHRYON',
        'source_run_id':'SYNTHETIC-AETHRYON-R1','evidence_ids':['E-SYNTH']}
        for rid,dim,level in [('R-TECH','technological','ALTO'),('R-OPS','operational','MEDIO')]]
    return p

def minimal_plan(price='10', quantity='1', digits=2):
    p=skeleton('SYNTHETIC-MINIMAL');p['minor_unit_digits']=digits
    p['horizon']['months']=1;p['variables']=[variable('PRICE','MXN',price),variable('Q','unit',quantity)]
    p['resources']=[resource('R','consumable','unit','PRICE')]
    p['nodes']=[use('LEAF','R','Q')];p['root_node_id']='LEAF'
    return p

def domain_plan(project, items):
    p=skeleton(project);p['horizon']['months']=12;p['variables']=[variable('ONE','1',1)]
    children=[]
    for index,(name,kind,unit,qty,price,cost_class,recurring) in enumerate(items):
        rid='R'+str(index);qid='Q'+str(index);pid='P'+str(index);nid='N'+str(index)
        p['variables'] += [variable(qid,unit,*qty),variable(pid,'MXN',price)]
        p['resources'].append(resource(rid,kind,unit,pid,name=name))
        schedule={'kind':'recurring','start_month':0,'end_month_exclusive':12,'interval_months':1} if recurring else None
        p['nodes'].append(use(nid,rid,qid,cost_class,schedule));children.append((nid,'ONE'))
    p['nodes'].append(assembly('PROJECT',children))
    return p

def all_examples():
    return {'software':software_plan(),
        'construction':domain_plan('SYNTHETIC-CONSTRUCTION',[
            ('Crew labor','human_time','hour',(80,100,140),250,'capex',False),
            ('Concrete','consumable','m3',(8,10,12),3000,'capex',False),
            ('Owned tool','fixed_asset','tool',(1,1,1),5000,'capex',False)]),
        'infrastructure':domain_plan('SYNTHETIC-INFRASTRUCTURE',[
            ('Deployment engineer','human_time','hour',(12,16,24),700,'capex',False),
            ('Cloud compute','fixed_asset','instance',(2,3,5),1000,'opex',True),
            ('Network transfer','consumable','GB',(200,400,800),2,'opex',True)]),
        'business':domain_plan('SYNTHETIC-BUSINESS',[
            ('Launch research','human_time','hour',(10,20,30),400,'capex',False),
            ('Sales platform','fixed_asset','license',(1,1,1),1200,'opex',True),
            ('Order packaging','consumable','package',(100,200,300),8,'opex',True)])}

if __name__=='__main__':
    root=Path(__file__).resolve().parent/'examples'
    for name,p in all_examples().items():
        (root/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Four synthetic domain examples written')
