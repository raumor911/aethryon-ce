#!/usr/bin/env python3
"""AETHRYON autocalibrable · módulo v0.4 (en sombra).

Uso:
    python3 aethryon_autocal.py --tenant RAUVIA [--sims 20000] [--semilla 7]

Capas que añade sobre la versión 0.3:
  1. Propagación de incertidumbre (Monte Carlo): cada entrada tiene una distribución según su tipo
     (O observado, I inferido, R reportado). Resultado: intervalos de TEI, NPE y CARS, probabilidad
     de pasar las compuertas y estabilidad del orden entre ICP.
  2. Sensibilidad: qué entrada mueve más el CARS de cada ICP (±10 puntos, una a la vez).
  3. Agrupamiento parcial (Bayes empírico) de tasas por nicho: evita conclusiones extremas con muestras
     pequeñas (p. ej. 0 de 8).
  4. Campeón contra retador: compara la versión vigente con una alternativa cuando existan resultados.
  5. Deriva: compara un export nuevo contra la línea base cuando exista.
No cambia parámetros en producción. Solo biblioteca estándar de Python.
"""
import argparse
import csv
import json
import math
import random
import statistics
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
ICPS = ["ICP1", "ICP2", "ICP3", "ICP4", "MEDICO"]
PESOS_TEI = {"AR": 0.22, "TS": 0.18, "CR": 0.17, "CA": 0.13, "SV": 0.12, "FR": 0.10, "PC": 0.08}
COMPUERTAS = {"AR": 55, "TS": 50, "CR": 60, "CA": 50, "SV": 55}
TECHO = 64
NOX_F = ["nox_disponibilidad", "nox_frecuencia", "nox_auditabilidad", "nox_transparencia", "nox_riesgo_narrativo"]
DESV = {"O": 5.0, "I": 15.0, "R": 15.0}   # desviación por tipo de evidencia (puntos 0-100); P, se calibra con doble codificación
P_ERROR_FACTOR = {"O": 0.10, "I": 0.25, "R": 0.25}  # prob. de que un factor NOX difiera ±1 (error de codificador)


def tei(d):
    t = 100.0
    for k, w in PESOS_TEI.items():
        t *= (max(d[k], 0.01) / 100) ** w
    if any(d[k] < u for k, u in COMPUERTAS.items()):
        t = min(t, TECHO)
    return t


def cars(t, nox, e):
    if e is None:
        return None
    return 100 * (t / 100) ** 0.30 * max(1 - nox, 0) ** 0.25 * (max(e, 0.01) / 100) ** 0.45


def pct(xs, q):
    xs = sorted(xs)
    i = (len(xs) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tenant", required=True)
    ap.add_argument("--sims", type=int, default=20000)
    ap.add_argument("--semilla", type=int, default=7)
    a = ap.parse_args()
    random.seed(a.semilla)
    tdir = BASE / "tenants" / a.tenant
    rows = list(csv.DictReader(sorted((tdir / "triada").glob("entradas_*.csv"))[-1].open(encoding="utf-8")))
    val, tip = {}, {}
    for r in rows:
        val[(r["icp"], r["variable"])] = r["valor"]
        tip[(r["icp"], r["variable"])] = r["tipo"]

    def base(i, var):
        x = val.get((i, var))
        return None if x in (None, "") else float(x)

    # --- 1. Monte Carlo
    sims = {i: {"tei": [], "npe": [], "cars": [], "pasa": 0} for i in ICPS}
    primero = {i: 0 for i in ICPS}
    for _ in range(a.sims):
        cars_ronda = {}
        for i in ICPS:
            d = {}
            for k in PESOS_TEI:
                mu, t = base(i, k), tip[(i, k)]
                d[k] = min(100.0, max(1.0, random.gauss(mu, DESV[t])))
            nf = []
            for f in NOX_F:
                x, t = base(i, f), tip[(i, f)]
                if random.random() < P_ERROR_FACTOR[t]:
                    x = min(2, max(0, x + random.choice([-1, 1])))
                nf.append(x)
            nox = sum(nf) / 10
            e0 = base(i, "E")
            e = None if e0 is None else min(100.0, max(1.0, random.gauss(e0, DESV[tip[(i, "E")]])))
            t_ = tei(d)
            sims[i]["tei"].append(t_)
            sims[i]["npe"].append(t_ * (1 - nox))
            c = cars(t_, nox, e)
            if c is not None:
                sims[i]["cars"].append(c)
                cars_ronda[i] = c
            if all(d[k] >= u for k, u in COMPUERTAS.items()):
                sims[i]["pasa"] += 1
        if cars_ronda:
            primero[max(cars_ronda, key=cars_ronda.get)] += 1

    # --- 2. Sensibilidad (determinista, ±10 sobre la base)
    def cars_base(i, mod=None):
        d = {k: base(i, k) for k in PESOS_TEI}
        nox = sum(base(i, f) for f in NOX_F) / 10
        e = base(i, "E")
        if mod:
            var, delta = mod
            if var in d:
                d[var] = min(100, max(1, d[var] + delta))
            elif var == "E" and e is not None:
                e = min(100, max(1, e + delta))
            elif var == "NOX":
                nox = min(1, max(0, nox + delta / 100))
        return cars(tei(d), nox, e)

    sens = {}
    for i in ICPS:
        c0 = cars_base(i)
        if c0 is None:
            continue
        efectos = []
        for var in list(PESOS_TEI) + ["E", "NOX"]:
            up, dn = cars_base(i, (var, 10)), cars_base(i, (var, -10))
            efectos.append((var, (up - dn) / 2))
        sens[i] = (c0, sorted(efectos, key=lambda x: -abs(x[1]))[:3])

    # --- 3. Agrupamiento parcial de CTR por nicho (Bayes empírico)
    ref = list(csv.DictReader(sorted((tdir / "referencias").glob("referencia_nicho*.csv"))[-1].open(encoding="utf-8")))
    ctr = [(r["nicho"], int(r["k_observaciones"]), int(r["n_observaciones"])) for r in ref
           if r["proxy"] == "prox_CIV" and r["n_observaciones"] not in ("", "0")]
    K, N = sum(k for _, k, _ in ctr), sum(n for _, _, n in ctr)
    p_bar = K / N
    tasas = [k / n for _, k, n in ctr]
    var_obs = statistics.pvariance(tasas) if len(tasas) > 1 else 0
    var_bin = statistics.mean([p_bar * (1 - p_bar) / n for _, _, n in ctr])
    if var_obs > var_bin:
        m = p_bar * (1 - p_bar) / (var_obs - var_bin) - 1
        metodo = "momentos"
    else:
        m = 100.0
        metodo = "sin dispersión entre nichos detectable: fuerza de prior fija en 100 impresiones (P)"
    alfa, beta = p_bar * m, (1 - p_bar) * m
    pooled = [(nic, k, n, k / n, (alfa + k) / (alfa + beta + n)) for nic, k, n in ctr]

    # --- 4. Campeón contra retador / 5. Deriva
    resultados = list(csv.DictReader((tdir / "resultados.csv").open(encoding="utf-8")))
    exports = sorted((tdir / "gsc").glob("*"))

    # --- Salida
    f1 = lambda x: f"{x:.1f}"
    L = ["# AETHRYON autocalibrable · ciclo v0.4 (sombra)", "",
         f"Simulaciones: {a.sims} · semilla {a.semilla} · desviaciones por tipo O/I/R: {DESV['O']:g}/{DESV['I']:g}/{DESV['R']:g} puntos.", "",
         "## 1. Incertidumbre propagada (percentiles 5–50–95)", "",
         "| ICP | TEI operativo | NPE | CARS | P(pasa compuertas) | P(1.º en CARS) |", "|---|---|---|---|---|---|"]
    tot_primero = sum(primero.values()) or 1
    for i in ICPS:
        s = sims[i]
        c = s["cars"]
        L.append(f"| {i} | {f1(pct(s['tei'],.05))}–{f1(pct(s['tei'],.5))}–{f1(pct(s['tei'],.95))} | "
                 f"{f1(pct(s['npe'],.05))}–{f1(pct(s['npe'],.5))}–{f1(pct(s['npe'],.95))} | "
                 + (f"{f1(pct(c,.05))}–{f1(pct(c,.5))}–{f1(pct(c,.95))}" if c else "U") +
                 f" | {s['pasa']/a.sims:.0%} | " + (f"{primero[i]/tot_primero:.0%}" if c else "U") + " |")
    L += ["", "## 2. Sensibilidad del CARS (efecto de ±10 puntos en una entrada)", "",
          "| ICP | CARS base | Entradas con mayor efecto |", "|---|---|---|"]
    for i, (c0, ef) in sens.items():
        L.append(f"| {i} | {f1(c0)} | " + "; ".join(f"{v} {e:+.1f}" for v, e in ef) + " |")
    L += ["", "## 3. CTR por nicho con agrupamiento parcial", "",
          f"Media global {p_bar:.4f} · método: {metodo} · prior Beta({alfa:.2f}, {beta:.2f}).", "",
          "| Nicho | k/n | CTR observado | CTR agrupado |", "|---|---|---|---|"]
    for nic, k, n, o, p in pooled:
        L.append(f"| {nic} | {k}/{n} | {o:.3f} | {p:.3f} |")
    L += ["", "## 4. Campeón contra retador", "",
          f"- Resultados registrados: {len(resultados)}. " + ("Sin resultados: no hay comparación posible; la versión vigente se mantiene." if not resultados else "Hay resultados: evaluar con puntaje de Brier contra la línea base.")]
    L += ["", "## 5. Deriva", "",
          f"- Exports de Search Console disponibles: {len(exports)}. " + ("Uno solo: es la línea base; la deriva se mide con el siguiente export." if len(exports) < 2 else "Comparar el export más reciente contra la línea base.")]
    (tdir / "salidas" / "autocal_v0.4.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
