#!/usr/bin/env python3
"""Cálculo de referencia por nicho (versión 0.2, en sombra).

Uso:
    python3 calculo_referencia.py --tenant RAUVIA

Proxies por nicho (no son los constructos de AETHRYON):
  - prox_NOX: suma de cinco factores codificados de 0 a 2, dividida entre 10.
  - prox_CONV: fuentes con la misma intención y solución concreta (intervalo de Wilson).
  - prox_TYCHE: participación de impresiones de páginas del nicho sobre el total exportado de páginas.
  - prox_CIV: CTR por nicho (clics entre impresiones), intervalo de Wilson.
Escribe referencias/referencia_nicho_v0.2.csv, salidas/referencia_calculada.md y una fila nueva
en ajuste/historial.csv si la versión aún no está registrada (solo agregar).
No modifica predicciones.csv. Solo biblioteca estándar de Python.
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
TENANTS = BASE / "tenants"
NICHOS = ["ICP1", "ICP2", "ICP3", "ICP4", "MEDICO"]
VERSION = "0.2.0"


def leer(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def to_num(v):
    try:
        return float(str(v).replace("%", "").replace(",", ".").strip())
    except ValueError:
        return 0.0


def wilson(k, n, z=1.96):
    if n == 0:
        return None, None
    p = k / n
    denom = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / denom
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centro - margen), min(1.0, centro + margen)


def ruta_de(url):
    return urlparse(url).path.rstrip("/") or "/"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tenant", required=True)
    args = ap.parse_args()
    tdir = TENANTS / args.tenant
    gdir = sorted(p for p in (tdir / "gsc").glob("*") if p.is_dir())[-1]
    hoy = date.today().isoformat()

    paginas = leer(gdir / "busqueda_paginas.csv")
    mapeo = {r["ruta"]: r["nicho"] for r in leer(tdir / "referencias" / "mapeo_paginas_nicho.csv")}
    nox_rows = leer(tdir / "referencias" / "codificacion_nox.csv")
    conv_rows = leer(tdir / "referencias" / "codificacion_conv.csv")

    # Agregados por nicho desde las páginas exportadas
    total_impr = sum(to_num(r["Impresiones"]) for r in paginas)
    total_clics = sum(to_num(r["Clics"]) for r in paginas)
    agg = {n: {"impr": 0.0, "clics": 0.0} for n in NICHOS + ["transversal"]}
    sin_mapa = set()
    for r in paginas:
        ruta = ruta_de(r["Páginas principales"])
        nicho = mapeo.get(ruta)
        if nicho == "fuera_del_mapa":
            nicho = "MEDICO"
        if nicho is None:
            nicho = "transversal"
            sin_mapa.add(ruta)
        agg[nicho]["impr"] += to_num(r["Impresiones"])
        agg[nicho]["clics"] += to_num(r["Clics"])

    coherencia = []
    resumen = {"NOX": {}, "CONV": {}, "TYCHE": {}, "CIV": {}}
    filas = []

    # prox_NOX
    for n in NICHOS:
        puntajes = [float(x["puntaje"]) for x in nox_rows if x["nicho"] == n]
        suma = sum(puntajes)
        valor = suma / 10
        if len(puntajes) != 5 or any(not (0 <= p <= 2) for p in puntajes):
            coherencia.append(f"prox_NOX {n}: factores inválidos")
        if not (0 <= valor <= 1):
            coherencia.append(f"prox_NOX {n}: valor fuera de [0,1]")
        resumen["NOX"][n] = (suma, valor)
        filas.append({"proxy": "prox_NOX", "nicho": n, "distribucion_prior": "no aplica (puntuación)",
                      "a": "", "b": "", "n_observaciones": len(puntajes), "k_observaciones": "",
                      "valor_punto": f"{valor:.2f}", "intervalo_inf": "U", "intervalo_sup": "U",
                      "origen_prior": "codificación de 5 factores (I), un codificador",
                      "estado": "calculado sin doble codificación", "peso_en_decision": "0",
                      "nota": f"suma {suma:g} de 10; incertidumbre U hasta doble codificación"})

    # prox_CONV
    for n in NICHOS:
        f = [x for x in conv_rows if x["nicho"] == n]
        m = len(f)
        k = sum(1 for x in f if x["misma_intencion"] == "1" and x["solucion_concreta"] == "1")
        lo, hi = wilson(k, m)
        resumen["CONV"][n] = (k, m, lo, hi)
        if k > m:
            coherencia.append(f"prox_CONV {n}: k mayor que n")
        a, b = (1 + k, 1 + m - k) if m else ("", "")
        filas.append({"proxy": "prox_CONV", "nicho": n, "distribucion_prior": "beta",
                      "a": a, "b": b, "n_observaciones": m, "k_observaciones": k,
                      "valor_punto": f"{k/m:.2f}" if m else "U",
                      "intervalo_inf": f"{lo:.2f}" if lo is not None else "U",
                      "intervalo_sup": f"{hi:.2f}" if hi is not None else "U",
                      "origen_prior": "fuentes codificadas (W01 a W14)",
                      "estado": "calculado" if m >= 3 else "U por tamaño (n<3)",
                      "peso_en_decision": "0", "nota": "convergencia de fuentes, no de capacidades"})

    # prox_TYCHE (base: suma de páginas exportadas)
    for n in NICHOS:
        k = agg[n]["impr"]
        lo, hi = wilson(round(k), round(total_impr))
        resumen["TYCHE"][n] = (k, total_impr, lo, hi)
        if k > total_impr:
            coherencia.append(f"prox_TYCHE {n}: impresiones mayores que el total")
        a, b = 1 + round(k), 1 + round(total_impr) - round(k)
        filas.append({"proxy": "prox_TYCHE", "nicho": n, "distribucion_prior": "beta",
                      "a": a, "b": b, "n_observaciones": round(total_impr), "k_observaciones": round(k),
                      "valor_punto": f"{k/total_impr:.3f}", "intervalo_inf": f"{lo:.3f}", "intervalo_sup": f"{hi:.3f}",
                      "origen_prior": "Search Console 2026-11-09 (páginas)", "estado": "calculado",
                      "peso_en_decision": "0", "nota": "participación de impresiones; no es demanda"})

    # prox_CIV (CTR por nicho)
    for n in NICHOS:
        k, m = round(agg[n]["clics"]), round(agg[n]["impr"])
        if m == 0:
            resumen["CIV"][n] = (0, 0, None, None)
            filas.append({"proxy": "prox_CIV", "nicho": n, "distribucion_prior": "beta", "a": 1, "b": 1,
                          "n_observaciones": 0, "k_observaciones": 0, "valor_punto": "U",
                          "intervalo_inf": "U", "intervalo_sup": "U", "origen_prior": "Search Console 2026-11-09",
                          "estado": "unknown", "peso_en_decision": "0", "nota": "sin impresiones en el nicho"})
            continue
        lo, hi = wilson(k, m)
        resumen["CIV"][n] = (k, m, lo, hi)
        if k > m:
            coherencia.append(f"prox_CIV {n}: clics mayores que impresiones")
        filas.append({"proxy": "prox_CIV", "nicho": n, "distribucion_prior": "beta", "a": 1 + k, "b": 1 + m - k,
                      "n_observaciones": m, "k_observaciones": k, "valor_punto": f"{k/m:.3f}",
                      "intervalo_inf": f"{lo:.3f}", "intervalo_sup": f"{hi:.3f}",
                      "origen_prior": "Search Console 2026-11-09 (páginas)", "estado": "calculado",
                      "peso_en_decision": "0", "nota": "CTR de páginas del nicho; n son impresiones, no personas"})

    # Verificaciones de coherencia de la exportación
    if sin_mapa:
        coherencia.append(f"Rutas sin mapeo (quedan en transversal): {len(sin_mapa)}")
    coherencia.append(f"Discrepancia de exportación: impresiones sumadas de páginas {total_impr:g} frente a 410 del gráfico; "
                      "la participación usa la suma de páginas")
    coherencia.append(f"Discrepancia de exportación: clics sumados de páginas {total_clics:g} frente a 8 del gráfico")
    pred_hash = hashlib.sha256((tdir / "predicciones.csv").read_bytes()).hexdigest()[:16]

    # Referencia versión 0.2 (archivo nuevo; el anterior no se toca)
    cols = ["proxy", "nicho", "distribucion_prior", "a", "b", "n_observaciones", "k_observaciones",
            "valor_punto", "intervalo_inf", "intervalo_sup", "origen_prior", "estado", "peso_en_decision", "nota"]
    with (tdir / "referencias" / "referencia_nicho_v0.2.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(filas)

    # Salida Markdown
    nox, conv, tyche, civ = resumen["NOX"], resumen["CONV"], resumen["TYCHE"], resumen["CIV"]
    L = [f"# Referencia calculada · {args.tenant} · versión {VERSION} (sombra)", "",
         f"Fecha de cálculo: {hoy}. Datos: Search Console 2026-11-09 y codificación de 14 fuentes (I).",
         "Un solo codificador: autorrevisión. Sin validación. Peso en decisión: 0.", "",
         "## Cómo se calcula", "",
         "- prox_NOX: suma de cinco factores codificados de 0 a 2, dividida entre 10. Es la estructura de la definición de trabajo, no el NOX de AETHRYON.",
         "- prox_CONV: fuentes con la misma intención y solución concreta, con intervalo de Wilson.",
         "- prox_TYCHE: impresiones de páginas del nicho sobre el total exportado de páginas. No es demanda.",
         "- prox_CIV: clics entre impresiones por nicho, con intervalo de Wilson. Es un CTR, no un CIV.",
         "- Posterior: Beta(1,1) actualizada con k éxitos de n observaciones.", "",
         "## Resultados", "",
         "| Proxy | ICP1 | ICP2 | ICP3 | ICP4 | MEDICO |", "|---|---|---|---|---|---|",
         "| prox_NOX (suma/10) | " + " | ".join(f"{nox[n][1]:.2f} ({nox[n][0]:g}/10)" for n in NICHOS) + " |",
         "| prox_CONV (k/n, IC 95%) | " + " | ".join(
             (f"{conv[n][0]}/{conv[n][1]} ({conv[n][2]:.2f}–{conv[n][3]:.2f})" if conv[n][1] >= 3 else f"U (n={conv[n][1]})") for n in NICHOS) + " |",
         "| prox_TYCHE (participación) | " + " | ".join(f"{tyche[n][0]/tyche[n][1]:.3f}" for n in NICHOS) + " |",
         "| prox_CIV (CTR, k/n) | " + " | ".join(
             (f"{civ[n][0]}/{civ[n][1]} ({civ[n][0]/civ[n][1]:.3f})" if civ[n][1] else "U") for n in NICHOS) + " |",
         ""]
    top_tyche = max(NICHOS, key=lambda n: tyche[n][0])
    con_muestra = [n for n in NICHOS if conv[n][1] >= 3]
    top_conv = max(con_muestra, key=lambda n: conv[n][0] / conv[n][1]) if con_muestra else "U"
    top_nox = max(NICHOS, key=lambda n: nox[n][1])
    L += ["## Lectura (generada)", "",
          f"- Mayor participación de impresiones: {top_tyche}.",
          f"- Mayor convergencia observada, con n de al menos 3: {top_conv}.",
          f"- Mayor NOX de trabajo: {top_nox}, con un solo codificador.",
          "- Ninguna cifra sale de una validación: son líneas base para la calibración.", "",
          "## Coherencia", ""]
    L += [f"- {c}" for c in coherencia] or ["- Sin incoherencias."]
    L += ["", f"Huella de predicciones.csv (sin cambios): {pred_hash}."]
    (tdir / "salidas" / "referencia_calculada.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # Historial solo agregar; una fila por versión, sin duplicar
    hist = tdir / "ajuste" / "historial.csv"
    existentes = leer(hist) if hist.exists() and hist.stat().st_size > 0 else []
    if not any(h["version_nueva"] == VERSION for h in existentes):
        nuevo = not hist.exists() or hist.stat().st_size == 0
        with hist.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if nuevo:
                w.writerow(["fecha", "version_anterior", "version_nueva", "cambio", "estado", "huella_predicciones", "aprobado_por"])
            w.writerow([hoy, "0.1.0", VERSION, "referencia calculada por nicho (sin validación)", "sombra", pred_hash, "pendiente"])
    ver = json.loads((tdir / "ajuste" / "version.json").read_text(encoding="utf-8"))
    (tdir / "ajuste" / "version.json").write_text(json.dumps(ver, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Referencia {VERSION}: {len(filas)} filas. Verificaciones: {len(coherencia)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
