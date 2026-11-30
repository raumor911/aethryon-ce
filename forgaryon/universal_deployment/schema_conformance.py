"""Optional independent QA. Requires only for this script: requirements-qa.txt."""
import copy
import importlib.metadata
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from forgaryon._quantification_v1.core_engine import ContractValidator, PlanError
from examples_factory import modular_plan,business_plan,technical_plan,construction_plan

def all_examples():return {"modular":modular_plan(),"business":business_plan(),"it":technical_plan(),"construction":construction_plan()}
def software_plan():return business_plan()

ROOT=Path(__file__).resolve().parent

def run():
    schema=json.loads((ROOT/'execution-plan.schema.json').read_text())
    Draft202012Validator.check_schema(schema)
    reference=Draft202012Validator(schema);local=ContractValidator(schema)
    count=0;valid=0;invalid=0
    def check(plan,label):
        nonlocal count,valid,invalid
        expected=reference.is_valid(plan)
        try:local.validate(plan);actual=True
        except PlanError:actual=False
        if expected!=actual:raise AssertionError('Validator disagreement: '+label)
        count+=1
        if expected:valid+=1
        else:invalid+=1
    for name,plan in all_examples().items():check(plan,name)
    plan=software_plan()
    paths=[];stack=[([],plan)]
    while stack:
        path,value=stack.pop()
        if isinstance(value,dict):
            paths.append((path,tuple(value)))
            for key,child in value.items():
                if isinstance(child,(dict,list)):stack.append((path+[key],child))
        elif isinstance(value,list):
            for index,child in enumerate(value):
                if isinstance(child,(dict,list)):stack.append((path+[index],child))
    def target(p,path):
        for token in path:p=p[token]
        return p
    for path,keys in paths:
        p=copy.deepcopy(plan);target(p,path)['unexpected_field']=True;check(p,'unknown:'+str(path))
        for key in keys:
            p=copy.deepcopy(plan);del target(p,path)[key];check(p,'missing:'+str(path+[key]))
            for value in (None,False,0.5):
                p=copy.deepcopy(plan);target(p,path)[key]=value;check(p,'type:'+str(path+[key])+':'+repr(value))
    result={'reference':'jsonschema '+importlib.metadata.version('jsonschema'),
            'meta_schema':'Draft 2020-12 PASS','corpus_cases':count,
            'structurally_valid':valid,'structurally_invalid':invalid,
            'agreements':count,'disagreements':0,
            'scope':'Schema structure only. Graph closure, cycles, chronology, units and arithmetic have separate core tests.'}
    (ROOT/'reports/schema-conformance.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':run()
