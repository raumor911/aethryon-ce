"""Independent QA against jsonschema, not a runtime dependency."""
import copy
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from forgaryon._quantification_v1.core_engine import ContractValidator, PlanError, load_json

ROOT=Path(__file__).resolve().parent
def run():
    stats={'reference':'jsonschema 4.25.1 / Draft202012Validator','schemas':[], 'cases':0,'disagreements':0}
    for filename in ('execution-plan.schema.json','calibration-context.schema.json','historical-replay.schema.json'):
        schema=load_json((ROOT/filename).read_text());Draft202012Validator.check_schema(schema)
        ref=Draft202012Validator(schema);local=ContractValidator(schema)
        if filename=='execution-plan.schema.json':
            inputs=[load_json(p.read_text()) for p in sorted((ROOT/'examples').glob('*_calibrated.json'))]
        elif filename=='calibration-context.schema.json':
            inputs=[load_json((ROOT/'calibration_profile_example.json').read_text()),
                    load_json((ROOT/'examples/omar_calibration_context.json').read_text())]
        else:inputs=[load_json((ROOT/'examples/omar_replay_input.json').read_text())]
        def check(value):
            expected=ref.is_valid(value)
            try:local.validate(value);actual=True
            except PlanError:actual=False
            if expected!=actual:raise AssertionError('Validator disagreement: '+filename)
            stats['cases']+=1
        for value in inputs:check(value)
        sample=inputs[0];stack=[([],sample)]
        def target(value,path):
            for token in path:value=value[token]
            return value
        while stack:
            path,value=stack.pop()
            if isinstance(value,dict):
                mutant=copy.deepcopy(sample);target(mutant,path)['unexpected']=True;check(mutant)
                for key,child in value.items():
                    mutant=copy.deepcopy(sample);del target(mutant,path)[key];check(mutant)
                    for invalid in (None,False,0.5):
                        mutant=copy.deepcopy(sample);target(mutant,path)[key]=invalid;check(mutant)
                    if isinstance(child,(dict,list)):stack.append((path+[key],child))
            elif isinstance(value,list):
                for index,child in enumerate(value):
                    if isinstance(child,(dict,list)):stack.append((path+[index],child))
        stats['schemas'].append({'file':filename,'meta_schema':'PASS'})
    (ROOT/'evidence/schema_conformance.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2))
if __name__=='__main__':run()
