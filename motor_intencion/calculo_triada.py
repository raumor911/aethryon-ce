#!/usr/bin/env python3
"""Tríada TYCHE · NOX · ELYTHERION por ICP (versión de trabajo 0.3, en sombra).

Uso:
    python3 calculo_triada.py --tenant RAUVIA

Estructura tomada de NEXARYON-CI V1.0.0 §14.2 (documento interno, pesos iniciales = hipótesis expertas):
TEI con media geométrica ponderada de siete dimensiones, compuertas críticas con techo,
TCI de confianza, NPE = TEI·(1−NOX) y CARS con pesos 0.30/0.25/0.45.
NOX aquí es la opacidad de la vitrina (cinco factores 0-2 sobre la UEC, suma/10).
E (ELYTHERION) es una estimación desde el documento ICP; si es U, CARS queda U.
CIV no se calcula por ICP: se calcula por UEC contra un objetivo de canal.
Lee tenants/<T>/triada/entradas_v0.3.csv. Escribe salidas/triada_icp_v0.3.md.
"""
import argparse
import csv
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
ICPS = ["ICP1", "ICP2", "ICP3", "ICP4", "MEDICO"]
PESOS_TEI = {"AR": 0.22, "TS": 0.18, "CR": 0.17, "CA": 0.13, "SV": 0.12, "FR": 0.10, "PC": 0.08}
COMPUERTAS = {"AR": 55, "TS": 50, "CR": 60, "CA": 50, "SV": 55}
TECHO = 64
PESOS_TCI = {"tci_QD": 0.25, "tci_CA": 0.20, "tci_TR": 0.20, "tci_SM": 0.15, "tci_AF": 0.10, "tci_VE": 0.10}
NOX_F = ["nox_disponibilidad", "nox_frecuencia", "nox_auditabilidad", "nox_transparencia", "nox_riesgo_narrativo"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tenant", required=True)
    a = ap.parse_args()
    tdir = BASE / "tenants" / a.tenant
    rows = list(csv.DictReader(sorted((tdir / "triada").glob("entradas_*.csv"))[-1].open(encoding="utf-8")))
    v = {}
    tipos = {}
    for r in rows:
        v[(r["icp"], r["variable"])] = r["valor"]
        tipos[(r["icp"], r["variable"])] = r["tipo"]

    def get(icp, var):
        x = v.get((icp, var), v.get(("*", var)))
        return None if x in (None, "") else (float(x) if var != "omega" else x)

    res = {}
    for i in ICPS:
        dims = {d: get(i, d) for d in PESOS_TEI}
        if any(x is None for x in dims.values()):
            tei = None
        else:
            tei = 100.0
            for d, w in PESOS_TEI.items():
                tei *= (max(dims[d], 0.0001) / 100) ** w
        fallas = [d for d, u in COMPUERTAS.items() if dims[d] is not None and dims[d] < u]
        tei_op = min(tei, TECHO) if (tei is not None and fallas) else tei
        nox_vals = [get(i, f) for f in NOX_F]
        nox = None if any(x is None for x in nox_vals) else sum(nox_vals) / 10
        E = get(i, "E")
        tci = sum(get(i, k) * w for k, w in PESOS_TCI.items())
        npe = None if tei_op is None or nox is None else tei_op * (1 - nox)
        cars = None
        if tei_op is not None and nox is not None and E is not None:
            cars = 100 * (tei_op / 100) ** 0.30 * (1 - nox) ** 0.25 * (E / 100) ** 0.45
        n_obs = sum(1 for d in PESOS_TEI if tipos.get((i, d)) == "O")
        res[i] = dict(dims=dims, tei=tei, tei_op=tei_op, fallas=fallas, nox=nox, E=E, tci=tci, npe=npe, cars=cars, n_obs=n_obs)

    f = lambda x, d=1: "U" if x is None else f"{x:.{d}f}"
    L = ["# Tríada TYCHE · NOX · ELYTHERION por ICP · versión 0.3 (sombra)", "",
         "Canal: búsqueda orgánica. Ventana: sep–nov 2026. Fuente: Search Console 2026-11-09, landings leídas el 2026-11-09 y documento ICP.",
         "Pesos iniciales del documento NEXARYON-CI (hipótesis expertas). Codificación de un solo evaluador: autorrevisión. Peso en decisión: 0.", "",
         "## Resultados", "",
         "| ICP | TEI | Compuertas fallidas | TEI operativo | NOX vitrina | NPE | E (ELYTHERION) | CARS | TCI | Dimensiones observadas |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for i in ICPS:
        r = res[i]
        L.append(f"| {i} | {f(r['tei'])} | {', '.join(r['fallas']) or 'ninguna'} | {f(r['tei_op'])} | {f(r['nox'],2)} | {f(r['npe'])} | {f(r['E'],0)} | {f(r['cars'])} | {f(r['tci'])} | {r['n_obs']} de 7 |")
    L += ["", "## Dimensiones de TYCHE (0–100)", "", "| ICP | AR | TS | CR | CA | SV | FR | PC |", "|---|---|---|---|---|---|---|---|"]
    for i in ICPS:
        d = res[i]["dims"]
        L.append(f"| {i} | " + " | ".join(f(d[k], 0) + ("ᴼ" if tipos.get((i, k)) == "O" else "ᴵ") for k in PESOS_TEI) + " |")
    L += ["", "ᴼ observado · ᴵ inferido con evidencia cualitativa.", "",
          "## CIV", "",
          "- No se calcula por ICP. Se calcula por UEC contra un objetivo de canal (editorial ≈ 0.20; landing de conversión ≈ 0.75, según el documento).",
          "- Las variables de entrada del CIV no aparecen como tabla en la copia convertida del documento: U hasta cotejar el original.", "",
          "## Lectura generada", ""]
    con_cars = [i for i in ICPS if res[i]["cars"] is not None]
    if con_cars:
        top = max(con_cars, key=lambda i: res[i]["cars"])
        L.append(f"- Mayor preparación de activación (CARS): {top} ({f(res[top]['cars'])}).")
    top_npe = max([i for i in ICPS if res[i]["npe"] is not None], key=lambda i: res[i]["npe"])
    L.append(f"- Mayor exposición neta (NPE): {top_npe} ({f(res[top_npe]['npe'])}).")
    pasan = [i for i in ICPS if not res[i]["fallas"]]
    L.append(f"- Pasan todas las compuertas críticas: {', '.join(pasan) or 'ninguno'}. El resto queda con exposición insuficiente según el documento.")
    for i in pasan:
        bordes = [d for d, u in COMPUERTAS.items() if res[i]["dims"][d] is not None and res[i]["dims"][d] - u <= 5]
        if bordes:
            L.append(f"- {i} pasa con margen de 5 puntos o menos en: {', '.join(bordes)}. El resultado es sensible a esas codificaciones.")
    L.append("- TCI entre 39 y 46: exposición probable, no demostrada.")
    (tdir / "salidas" / "triada_icp_v0.3.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    for i in ICPS:
        r = res[i]
        print(i, "TEI", f(r["tei"]), "op", f(r["tei_op"]), "NOX", f(r["nox"], 2), "NPE", f(r["npe"]), "E", f(r["E"], 0), "CARS", f(r["cars"]), "TCI", f(r["tci"]), "fallas", r["fallas"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
