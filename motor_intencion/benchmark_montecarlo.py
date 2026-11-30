#!/usr/bin/env python3
"""Monte Carlo exploratorio de RIE, CIV, convergencia y global para un benchmark RAUVIA.

No implementa ni sustituye NOX_E/NOX_V ni el propagador oficial de AETHRYON.
Entrada: JSON con scores anclados y evidencia O/I/U. Salida: JSON a stdout.
Las incertidumbres son supuestos iniciales; la simulación no calibra por sí sola.
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

VERSION = "0.1.1"
RISK_WEIGHTS = {"availability": 0.2, "freshness": 0.2, "auditability": 0.2,
                "commercial_transparency": 0.2, "narrative_risk": 0.2}
CIV_WEIGHTS = {"D_V": 0.25, "P_V": 0.20, "A_V": 0.15,
               "B_V": 0.15, "F_V": 0.15, "L_V": 0.10}
P_ERROR = {"O": 0.10, "I": 0.25}
SD_CONT = {"O": 0.05, "I": 0.15}


def qtile(values, p):
    s = sorted(values)
    x = (len(s) - 1) * p
    lo, hi = math.floor(x), math.ceil(x)
    return s[lo] + (s[hi] - s[lo]) * (x - lo)


def validate_score(obj, name, lo, hi):
    if not isinstance(obj, dict) or obj.get("status") not in {"O", "I", "U"}:
        raise ValueError(f"{name}: status debe ser O, I o U")
    st = obj["status"]
    if st == "U":
        if obj.get("value") is not None:
            raise ValueError(f"{name}: U debe usar value=null")
    else:
        val = obj.get("value")
        if not isinstance(val, (int, float)) or not lo <= val <= hi:
            raise ValueError(f"{name}: value fuera de [{lo},{hi}]")
        if not obj.get("reason"):
            raise ValueError(f"{name}: O/I requiere razón de evidencia")
    return obj


def draw_ordinal(obj, rng):
    st, v = obj["status"], obj.get("value")
    if st == "U":
        return rng.choice((0, 1, 2))
    if rng.random() < P_ERROR[st]:
        v = max(0, min(2, v + rng.choice((-1, 1))))
    return v


def draw_continuous(obj, rng):
    st, v = obj["status"], obj.get("value")
    if st == "U":
        return rng.random()
    return max(0.0, min(1.0, rng.gauss(v, SD_CONT[st])))


def run(data, sims, seed):
    if sims < 1000:
        raise ValueError("sims debe ser >= 1000")
    for k in RISK_WEIGHTS:
        validate_score(data.get("risk", {}).get(k), f"risk.{k}", 0, 2)
    for k in CIV_WEIGHTS:
        validate_score(data.get("civ", {}).get(k), f"civ.{k}", 0, 1)
    conv = data.get("convergence")
    if not isinstance(conv, list) or not conv:
        raise ValueError("convergence debe ser una lista no vacía")
    conv_normalized = []
    for i, x in enumerate(conv):
        validate_score(x, f"convergence[{i}]", 0, 2)
        y = dict(x)
        if y["status"] != "U":
            y["value"] = y["value"] / 2
        conv_normalized.append(y)
    rng = random.Random(seed)
    samples = {k: [] for k in ("RIE", "CIV", "convergence", "global")}
    for _ in range(sims):
        rie = sum(draw_ordinal(data["risk"][k], rng) * w
                  for k, w in RISK_WEIGHTS.items()) / 2
        civ = sum(draw_continuous(data["civ"][k], rng) * w
                  for k, w in CIV_WEIGHTS.items())
        cv = sum(draw_continuous(x, rng) for x in conv_normalized) / len(conv_normalized)
        glob = 100 * (0.35 * civ + 0.35 * cv + 0.30 * (1 - rie))
        for k, v in zip(samples, (rie, civ, cv, glob)):
            samples[k].append(v)
    stats = {}
    for k, vals in samples.items():
        stats[k] = {"mean": sum(vals) / sims, "p5": qtile(vals, .05),
                    "p50": qtile(vals, .50), "p95": qtile(vals, .95)}
    return {
        "model": f"benchmark_mc_v{VERSION}", "status": "ESCENARIO_PRELIMINAR",
        "run_id": data.get("run_id"), "site_id": data.get("site_id"), "cutoff": data.get("cutoff"),
        "simulations": sims, "seed": seed,
        "uncertainty": {"ordinal_error_probability": P_ERROR,
                        "continuous_error_sd": SD_CONT,
                        "unknown_prior": "discrete uniform {0,1,2} for risk; continuous uniform [0,1] otherwise",
                        "dependence": "independent draws; no cross-indicator correlation model"},
        "weights": {"risk": RISK_WEIGHTS, "civ": CIV_WEIGHTS,
                    "convergence": "equal mean of supplied criteria"},
        "inputs": data, "results": stats,
        "limitations": ["exploratory, not calibrated with observed outcomes",
                        "RIE is a local benchmark proxy, not NOX_E/NOX_V",
                        "global score is simulated conditional on entered judgments and error assumptions"]
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--sims", type=int, default=20000)
    ap.add_argument("--seed", type=int, required=True)
    a = ap.parse_args()
    try:
        data = json.loads(Path(a.input).read_text(encoding="utf-8"))
        print(json.dumps(run(data, a.sims, a.seed), ensure_ascii=False, indent=2))
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
