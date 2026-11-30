#!/usr/bin/env python3
"""Resuelve, de forma matricial, las entradas de visibilidad de CI V1.0.0 §8.15.9 para un CIV bruto objetivo.

CIV = w · x, con w = (0.25, 0.20, 0.15, 0.15, 0.15, 0.10) y x = (D_V, P_V, A_V, B_V, F_V, L_V) en [0, 1].
Una sola ecuación y seis incógnitas: hay infinitas soluciones. Se reportan dos soluciones explícitas:
  A) equidistribuida: x = t · 1 (todas las entradas igual al CIV objetivo; cumple w · 1 = 1).
  B) mínima norma: x = t · w / ||w||² (mínima suma de cuadrados; Lagrange sobre w · x = t).
Solo son referencias matemáticas. No son observaciones de las UEC.

Uso: python3 resolver_civ.py --tenant RAUVIA --calendario diciembre_2026
"""
import argparse, json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOMBRES = ["D_V", "P_V", "A_V", "B_V", "F_V", "L_V"]
W = [Fraction(25, 100), Fraction(20, 100), Fraction(15, 100), Fraction(15, 100), Fraction(15, 100), Fraction(10, 100)]
CIV_STAR = Fraction(20, 100)


def civ(x):
    return sum(w * xi for w, xi in zip(W, x))


def f_civ(c, star=CIV_STAR):
    d = max(star, 1 - star)
    return 1 - abs(c - star) / d


def solucion_equidistribuida(t):
    return [t for _ in W]


def solucion_minima_norma(t):
    norma2 = sum(w * w for w in W)  # ||w||^2
    return [t * w / norma2 for w in W]


def valida(x):
    return all(0 <= xi <= 1 for xi in x)


def fmt(q):
    return f"{float(q):.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tenant", default="RAUVIA")
    ap.add_argument("--calendario", default="diciembre_2026")
    a = ap.parse_args()
    tdir = HERE / "tenants" / a.tenant / "calendario"
    metas = json.loads((tdir / f"metas_{a.calendario}.json").read_text(encoding="utf-8"))
    objetivos = [Fraction(str(metas["metas"]["CIV_bruto_min"])), Fraction(str(metas["metas"]["CIV_bruto_objetivo_alto"]))]

    resultados = []
    for t in objetivos:
        for nombre, sol in [("A_equidistribuida", solucion_equidistribuida), ("B_minima_norma", solucion_minima_norma)]:
            x = sol(t)
            resultados.append({"t": t, "solucion": nombre, "x": x, "check": civ(x), "valida": valida(x),
                               "f_civ": f_civ(civ(x))})

    # Entradas que cumplen la meta mínima con la solución B, para la referencia
    md = ["# CIV bruto · entradas de visibilidad (referencia matemática)", "",
          "Estado: referencia matemática. No son observaciones. Una ecuación, seis incógnitas: la solución no es única.",
          "Fórmula (CI V1.0.0 §8.15.9): CIV = 0.25·D_V + 0.20·P_V + 0.15·A_V + 0.15·B_V + 0.15·F_V + 0.10·L_V.",
          f"CIV* editorial = {fmt(CIV_STAR)} (decisión de Raúl, 2026-11-10).", "",
          "| Objetivo CIV bruto | Solución | " + " | ".join(NOMBRES) + " | CIV verificado | Válida (0–1) | F_CIV |",
          "|---|---|" + "---|" * len(NOMBRES) + "---|---|---|"]
    for r in resultados:
        md.append(f"| {fmt(r['t'])} | {r['solucion']} | " + " | ".join(fmt(v) for v in r["x"]) +
                  f" | {fmt(r['check'])} | {'sí' if r['valida'] else 'no'} | {fmt(r['f_civ'])} |")
    md += ["", "## Cómo leerlo", "",
           "- **A (equidistribuida):** todas las entradas valen igual al CIV objetivo. Es la solución más simple y no favorece ninguna entrada.",
           "- **B (mínima norma):** las entradas con mayor peso (D_V, P_V) reciben más valor. Es la solución que menos se aleja de cero en conjunto.",
           "- Con CIV\\* = 0.20, F_CIV es menor cuanto más alto es el CIV: esto replica el conflicto registrado en las metas.",
           "- Estos valores son una referencia para saber qué visibilidad por entrada haría falta. No demuestran que la visibilidad real de una UEC llegue ahí.", ""]

    out = tdir / "salidas"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"civ_inverso_{a.calendario}.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
