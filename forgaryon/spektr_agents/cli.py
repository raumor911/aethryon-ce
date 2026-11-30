"""Offline CLI: python3 cli.py validate examples/modular_solution.json"""
import argparse
import json
from pathlib import Path
from spektr.core import read_json, validate_solution
from spektr.forgaryon_bridge import make_handoff, execute_with_existing_forgaryon

ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("mode",choices=["validate","handoff","execute"])
p.add_argument("solution")
p.add_argument("--policy",default=str(ROOT/"policies/policy.json"))
p.add_argument("--mapping",default=str(ROOT/"examples/modular_mapping.json"))
p.add_argument("--forgaryon-plan",default=None)
p.add_argument("--output",default=None)
p.add_argument("--review-verified",action="store_true",help="Only after trusted AETHRYON host verified reviews; never set by model")
a=p.parse_args()
s=read_json(a.solution); policy=read_json(a.policy)
if a.mode=="validate": out=validate_solution(s,policy)
else:
    mapping=read_json(a.mapping)["mapping"]
    plan=read_json(a.forgaryon_plan) if a.forgaryon_plan else None
    out=make_handoff(s,policy,mapping=mapping,forgaryon_plan=plan,review_verified=a.review_verified) if a.mode=="handoff" else execute_with_existing_forgaryon(s,policy,plan,mapping,review_verified=a.review_verified)
text=json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)
if a.output:
    path=Path(a.output)
    if path.exists(): raise SystemExit("Refusing to overwrite existing output")
    path.write_text(text+"\n",encoding="utf-8")
else: print(text)
