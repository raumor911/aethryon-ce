"""FORGARYON Universal 0.2.0 — frozen arithmetic plus domain-typed operational DAG."""
import argparse
import hashlib
from pathlib import Path
import json
import sys
from .contracts import ROOT,validate_plan,financial_projection
from .deployment_engine import generate_deployment
from .resource_model import resource_descriptor
from ._quantification_v1.core_engine import quantify as quantify_v1, canonical, load_json, digest, PlanError

VERSION='0.2.0'

def quantify(plan,parallel=True):
    validate_plan(plan)
    projected=financial_projection(plan)
    financial=quantify_v1(projected,parallel=parallel)
    deployment=generate_deployment(plan,financial)
    names=['execution-plan.schema.json','forgaryon/contracts.py','forgaryon/universal_engine.py',
           'forgaryon/deployment_engine.py','forgaryon/deployment_profiles.py','forgaryon/resource_model.py',
           'forgaryon/_quantification_v1/core_engine.py','forgaryon/_quantification_v1/execution-plan.schema.json']
    files={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names}
    result={'engine':'FORGARYON-UNIVERSAL','engine_version':VERSION,'schema_version':plan['schema_version'],
        'project_id':plan['project_id'],'revision':plan['revision'],'input_sha256':digest(plan),
        'implementation_files':files,'implementation_sha256':digest(files),
        'financial_projection_version':'1.0.0','financial_projection_sha256':digest(projected),
        'status':financial['status'],'quantification':financial,'deployment_execution_plan':deployment,
        'primary_domain':plan['deployment_plan']['domain'],
        'resource_catalog':[resource_descriptor(r).export() for r in sorted(plan['resources'],key=lambda r:r['id'])],
        'external_action_authorized':False,'actions_executed':False}
    return {**result,'result_sha256':digest(result)}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('--output');p.add_argument('--sequential',action='store_true')
    args=p.parse_args(argv)
    try:
        result=quantify(load_json(Path(args.input).read_text(encoding='utf-8')),parallel=not args.sequential)
        value=canonical(result)+'\n'
        if args.output:
            with Path(args.output).open('x',encoding='utf-8') as f:f.write(value)
        else:print(value,end='')
        return 0
    except (PlanError,ValueError,OSError,RecursionError) as exc:
        print(json.dumps({'status':'BLOCKED','result':None,'error':str(exc)},ensure_ascii=False),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
