#!/usr/bin/env python3
"""Calcula NOX de calendario, convergencia (CONV) y TYCHE para un calendario de publicación.

Uso: python3 calcular_calendario.py --tenant RAUVIA --calendario diciembre_2026

Entrada: tenants/<T>/calendario/<calendario>_codificacion.csv (codificación por pieza).
Salida: tenants/<T>/calendario/salidas/<calendario>.md y <calendario>_resultados.csv

Reglas (método de calculo_referencia.py y calculo_triada.py):
- NOX de pieza = suma de 5 factores codificados 0-2, dividida entre 10. NOX de calendario = media de las piezas con factores completos.
- CONV = piezas con intención documentada / piezas planeadas, con intervalo de Wilson 95%. Solo se reporta con n >= 3.
- TYCHE: TEI geométrico de 7 dimensiones con los pesos de calculo_triada.py. Si falta alguna dimensión, TEI = null.
- Valores faltantes = U (null). Nunca se rellenan con cero.
- Codificación de un solo evaluador: autorrevisión. Peso en decisión: 0.
"""
import argparse, csv, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PESOS_TEI = {"AR": 0.22, "TS": 0.18, "CR": 0.17, "CA": 0.13, "SV": 0.12, "FR": 0.10, "PC": 0.08}
FACTORES_NOX = ["disponibilidad", "frecuencia", "auditabilidad", "transparencia", "riesgo_narrativo"]


def wilson(k, n, z=1.96):
    if n == 0:
        return None, None
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, centro - margen), min(1.0, centro + margen)


def fmt(x, d=2):
    return "U" if x is None else f"{x:.{d}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tenant", default="RAUVIA")
    ap.add_argument("--calendario", default="diciembre_2026")
    a = ap.parse_args()
    tdir = HERE / "tenants" / a.tenant
    cod_path = tdir / "calendario" / f"{a.calendario}_codificacion.csv"
    with open(cod_path, encoding="utf-8", newline="") as f:
        piezas = list(csv.DictReader(f))

    # NOX por pieza: solo si los cinco factores están codificados
    nox_piezas, filas = [], []
    for p in piezas:
        vals = [p[k] for k in FACTORES_NOX]
        if all(v.strip() != "" for v in vals):
            nox = sum(float(v) for v in vals) / 10
            nox_piezas.append(nox)
        else:
            nox = None
        filas.append({"pieza": p["pieza_id"], "fecha": p["fecha_prevista"], "intencion": p["intencion_id"] or "U",
                      "NOX": nox, "documentada": p["intencion_documentada"] == "1"})

    nox_cal = sum(nox_piezas) / len(nox_piezas) if nox_piezas else None
    n_planeadas = len(piezas)
    k_conv = sum(1 for p in piezas if p["intencion_documentada"] == "1")
    conv_lo, conv_hi = wilson(k_conv, n_planeadas)
    conv_p = k_conv / n_planeadas if n_planeadas else None
    conv_txt = (f"{k_conv}/{n_planeadas} ({fmt(conv_lo)}–{fmt(conv_hi)})" if n_planeadas >= 3 else f"U (n={n_planeadas})")

    # Cobertura de intenciones ICP 2 (intenciones.csv: G05 a G08 del playbook GEO)
    intenciones_icp2 = {"INT-G05", "INT-G06", "INT-G07", "INT-G08"}
    cubiertas = {p["intencion_id"] for p in piezas if p["intencion_id"]} & intenciones_icp2
    ar = 100 * len(cubiertas) / len(intenciones_icp2)

    # TYCHE: dimensiones observadas en esta fase. Solo AR sale de datos; el resto espera publicación y Search Console.
    dims = {"AR": ar, "TS": None, "CR": None, "CA": None, "SV": None, "FR": None, "PC": None}
    faltan = [d for d, v in dims.items() if v is None]
    tei = None
    if not faltan:
        tei = 100.0
        for d, w in PESOS_TEI.items():
            tei *= (max(dims[d], 0.0001) / 100) ** w

    # Referencia de exposición ICP 2 (Search Console 2026-11-09); mismas fuentes que calculo_referencia.py
    impr_icp2 = 62
    total_paginas = 587   # suma de páginas del export (discrepancia con 410 del gráfico)
    total_grafico = 410
    tyche_base = impr_icp2 / total_paginas
    tyche_base_alt = impr_icp2 / total_grafico

    out_dir = tdir / "calendario" / "salidas"
    out_dir.mkdir(parents=True, exist_ok=True)
    res_csv = tdir / "calendario" / f"{a.calendario}_resultados.csv"
    with open(res_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["indicador", "valor", "estado", "nota"])
        w.writerow(["NOX_calendario", fmt(nox_cal), "calculado" if nox_cal is not None else "U",
                    f"media de {len(nox_piezas)} de {n_planeadas} piezas con factores completos"])
        w.writerow(["CONV_calendario", fmt(conv_p), "calculado" if n_planeadas >= 3 else "U",
                    f"intervalo Wilson 95% {fmt(conv_lo)}–{fmt(conv_hi)}"])
        w.writerow(["AR_cobertura_ICP2", fmt(ar, 1), "observado", f"{len(cubiertas)} de {len(intenciones_icp2)} intenciones ICP 2"])
        w.writerow(["TEI_calendario", fmt(tei, 1), "U" if tei is None else "calculado",
                    "faltan dimensiones: " + ", ".join(faltan)])
        w.writerow(["prox_TYCHE_ICP2_base", f"{tyche_base:.3f}", "observado",
                    f"62/587 impresiones (alt. 62/410 = {tyche_base_alt:.3f}); referencia, no del calendario"])

    md = [f"# Calendario {a.calendario} · NOX, CONV y TYCHE", "",
          "Estado: autorrevisión de un solo codificador. Peso en decisión: 0. Sin datos de publicación.", "",
          "## Resultados", "",
          "| Indicador | Valor | Estado | Nota |", "|---|---|---|---|",
          f"| NOX de calendario | {fmt(nox_cal)} | {'calculado' if nox_cal is not None else 'U'} | media de {len(nox_piezas)} de {n_planeadas} piezas |",
          f"| CONV (intención documentada / planeadas) | {conv_txt} | {'calculado' if n_planeadas >= 3 else 'U'} | Wilson 95% |",
          f"| AR (cobertura de intenciones ICP 2) | {fmt(ar, 1)} | observado | {len(cubiertas)} de {len(intenciones_icp2)} |",
          f"| TEI del calendario | {fmt(tei, 1)} | {'U' if tei is None else 'calculado'} | faltan: {', '.join(faltan)} |",
          f"| prox_TYCHE de referencia (ICP 2) | {tyche_base:.3f} | observado | 62/587; alt. 62/410 = {tyche_base_alt:.3f} |",
          "", "## Piezas", "", "| Pieza | Fecha | Intención | NOX pieza |", "|---|---|---|---|"]
    for r in filas:
        md.append(f"| {r['pieza']} | {r['fecha']} | {r['intencion']} | {fmt(r['NOX'])} |")
    md += ["", "## Lectura", "",
           "- El NOX del calendario mide la opacidad de los textos planeados. Sube cuando las piezas no citan fuentes; las fuentes se agregan antes de publicar.",
           "- El intervalo de CONV depende del número de piezas planeadas; con pocas piezas es muy amplio.",
           "- TEI no se calcula: TS, CA, SV, FR y PC necesitan publicación y datos de Search Console. No se rellenan con cero.",
           "- prox_TYCHE de referencia es la exposición actual de ICP 2, no del calendario. La discrepancia entre 587 y 410 sigue sin resolver.",
           ""]
    (out_dir / f"{a.calendario}.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
