"""SPEKTR v0.2.1: validate STRATOS/AXON/MORPHO JSON stage artifacts offline.
Usage: python3 agent_cli.py examples/stratos-modular-stage.json ... --case ... --evidence ...
Optional independent JSON Schema check requires `jsonschema` (QA only).
"""
import argparse
import json
from pathlib import Path
from spektr.agent_validation import validate_stages, StageContractError

def load(path):return json.loads(Path(path).read_text(encoding='utf8'))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stratos');p.add_argument('axon');p.add_argument('morpho')
    p.add_argument('--case',required=True);p.add_argument('--evidence',required=True,help='SPEKTR solution v0.2.0 file or JSON evidence array')
    p.add_argument('--check-schema',action='store_true',help='Perform optional jsonschema 2020-12 structural checks')
    a=p.parse_args(); stages=[load(x) for x in (a.stratos,a.axon,a.morpho)]
    root=Path(__file__).parent
    if a.check_schema:
        import jsonschema
        for name,stage in zip(('stratos','axon','morpho'),stages):
            schema=load(root/'schemas'/f'{name}-output.schema.json')
            jsonschema.validate(stage,schema)
    e=load(a.evidence); evidence=e if isinstance(e,list) else e.get('evidence')
    out=validate_stages(*stages,load(a.case),evidence)
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0

if __name__=='__main__':
    try:raise SystemExit(main())
    except (ValueError,StageContractError,KeyError) as e:
        print(json.dumps({'status':'blocked','error':str(e)},ensure_ascii=False))
        raise SystemExit(2)
