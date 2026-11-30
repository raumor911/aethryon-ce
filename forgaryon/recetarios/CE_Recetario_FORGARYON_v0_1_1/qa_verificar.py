#!/usr/bin/env python3
"""Validación reproducible del recetario CE. Solo biblioteca estándar Python."""
from pathlib import Path
from decimal import Decimal
import hashlib, json

ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/"recetario_ce_v0_1_1.json").read_text(encoding="utf-8"))
source=ROOT/"fuente_original"/"CE_catalogo_cotizador_parametrico_v01.xlsx"
assert hashlib.sha256(source.read_bytes()).hexdigest()==data["source"]["sha256"], "SHA fuente distinto"
assert len(data["recipes"])==37
assert sum(len(r["resources"]) for r in data["recipes"])==343
assert len(data["ce_concepts"])==169
assert len(data["alerts"])==data["counts"]["alert_records"]
blocked=[]
for r in data["recipes"]:
    rid=r["id"]
    inp=json.loads((ROOT/"qa_native_inputs"/f"{rid}.json").read_text(encoding="utf-8"))
    out=json.loads((ROOT/"qa_native_results"/f"{rid}.json").read_text(encoding="utf-8"))
    assert inp["schema_version"]=="2.3.0", rid
    assert out["state"]=="E3" and out["compliance_analysis"]["status"]=="REVIEW", rid
    assert out["totals"] is not None and not out["issues"], rid
    source_sum=sum((Decimal(x["source_amount"]) for x in r["resources"]),Decimal("0"))
    engine_sum=Decimal(out["lines"][0]["direct_unrounded"])
    assert abs(source_sum-engine_sum)<=Decimal("0.01"), rid
    base=Decimal(r["historical_price"]["direct_from_apu"])
    if abs(source_sum-base)>Decimal(".01"):
        blocked.append(rid)
assert len(blocked)==9,blocked
print(json.dumps({"status":"PASS","source_sha256_verified":True,"resource_recipes":37,"resource_rows":343,
"ce_concepts":169,"native_e3":37,"native_m02c_review":37,"not_reconciled":blocked,"production_ready":0},ensure_ascii=False,indent=2))
