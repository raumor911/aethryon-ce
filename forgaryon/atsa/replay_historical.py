import argparse
import json
from pathlib import Path
from forgaryon.historical_adapter import replay
from forgaryon._quantification_v1.core_engine import load_json, PlanError

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output',required=True);a=p.parse_args()
    try:
        result=replay(load_json(Path(a.input).read_text()))
        with Path(a.output).open('x') as f: f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        print(result['totals']['sale_total']);return 0
    except (ValueError,OSError) as e:
        print(json.dumps({'status':'BLOCKED','totals':None,'error':str(e)}));return 2

if __name__=='__main__':raise SystemExit(main())
