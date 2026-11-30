"""FORGARYON Universal 0.2.0 — frozen arithmetic plus domain-typed operational DAG."""
import argparse
import hashlib
from pathlib import Path
import json
import sys
from decimal import DecimalException
from .contracts import ROOT,validate_plan,financial_projection
from .deployment_engine import generate_deployment
from .resource_model import resource_descriptor
from .calibration_engine import apply_calibration
from ._quantification_v1.core_engine import quantify as quantify_v1, canonical, load_json, digest, PlanError

VERSION='0.3.0'

def quantify(plan,parallel=True,*,trust_registry=None):
    validate_plan(plan)
    calibrated,calibration_audit=apply_calibration(plan,trust_registry=trust_registry)
    from ._quantification_v1.core_engine import ContractValidator
    ContractValidator(load_json((ROOT/'upstream/universal_v0_2_0/execution-plan.schema.json').read_text())).validate(calibrated)
    projected=financial_projection(calibrated)
    financial=quantify_v1(projected,parallel=parallel)
    deployment=generate_deployment(calibrated,financial)
    names=['execution-plan.schema.json','forgaryon/contracts.py','forgaryon/universal_engine.py',
           'forgaryon/deployment_engine.py','forgaryon/deployment_profiles.py','forgaryon/resource_model.py',
           'forgaryon/_quantification_v1/core_engine.py','forgaryon/_quantification_v1/execution-plan.schema.json',
           'forgaryon/calibration_engine.py','calibration-context.schema.json',
           'upstream/universal_v0_2_0/execution-plan.schema.json']
    files={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names}
    result={'engine':'FORGARYON-UNIVERSAL','engine_version':VERSION,'schema_version':plan['schema_version'],
        'project_id':plan['project_id'],'revision':plan['revision'],'input_sha256':digest(plan),
        'implementation_files':files,'implementation_sha256':digest(files),
        'financial_projection_version':'1.0.0','financial_projection_sha256':digest(projected),
        'calibration':calibration_audit,
        'status':financial['status'],'quantification':financial,'deployment_execution_plan':deployment,
        'primary_domain':plan['deployment_plan']['domain'],
        'resource_catalog':[resource_descriptor(r).export() for r in sorted(plan['resources'],key=lambda r:r['id'])],
        'external_action_authorized':False,'actions_executed':False}
    return {**result,'result_sha256':digest(result)}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('--output');p.add_argument('--sequential',action='store_true');p.add_argument('--trust-registry')
    args=p.parse_args(argv)
    try:
        registry=load_json(Path(args.trust_registry).read_text()) if args.trust_registry else None
        result=quantify(load_json(Path(args.input).read_text(encoding='utf-8')),parallel=not args.sequential,trust_registry=registry)
        value=canonical(result)+'\n'
        if args.output:
            with Path(args.output).open('x',encoding='utf-8') as f:f.write(value)
        else:print(value,end='')
        return 0
    except (PlanError,ValueError,OSError,RecursionError,DecimalException) as exc:
        print(json.dumps({'status':'BLOCKED','result':None,'error':str(exc)},ensure_ascii=False),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
