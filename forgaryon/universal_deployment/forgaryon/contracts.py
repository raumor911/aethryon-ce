"""Schema validation and an explicit projection onto the frozen financial core."""
import copy
from pathlib import Path
from ._quantification_v1.core_engine import ContractValidator, load_json

ROOT=Path(__file__).resolve().parent.parent

def validate_plan(plan):
    ContractValidator(load_json((ROOT/'execution-plan.schema.json').read_text(encoding='utf-8'))).validate(plan)

def financial_projection(plan):
    result=copy.deepcopy(plan)
    result.pop('deployment_plan')
    result['schema_version']='FORGARYON-UQ-1.0.0'
    for resource in result['resources']:
        resource.pop('modality');resource.pop('subtype')
    return result
