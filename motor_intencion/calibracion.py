#!/usr/bin/env python3
"""Ciclo de calibración en sombra para el motor de intención (RAUVIA).

Uso:
    python3 calibracion.py --tenant RAUVIA

Lee referencias, hipótesis, predicciones y resultados del tenant y escribe
salidas/calibracion.md y salidas/propuestas.md. No cambia ajuste/ ni
parámetros: los cambios solo entran con una fila aprobada en
ajuste/aprobaciones.csv. Solo biblioteca estándar de Python.
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
TENANTS = BASE / "tenants"


def leer(path):
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows


def validar_csv(path):
    """Cada fila debe tener el mismo número de columnas que el encabezado."""
    errores = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            return [f"{path.name}: vacío"]
        for n, row in enumerate(reader, start=2):
            if row and len(row) != len(header):
                errores.append(f"{path.name} línea {n}: {len(row)} columnas, se esperaban {len(header)}")
    return errores


def wilson(k, n, z=1.96):
    """Intervalo de Wilson para una proporción (95%)."""
    if n == 0:
        return None, None
    p = k / n
    denom = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / denom
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centro - margen), min(1.0, centro + margen)


def evaluar_prediccion(p, resultados):
    obs = [r for r in resultados if r["id_prediccion"] == p["id"]]
    if not obs:
        return "pendiente", "sin observación"
    valores = []
    for r in obs:
        try:
            valores.append(float(r["valor_observado"]))
        except ValueError:
            pass
    if len(valores) < int(p["min_observaciones"]):
        return "U por tamaño", f"{len(valores)} de {p['min_observaciones']} observaciones"
    total = sum(valores) if p["metrica"].startswith(("impresiones", "clics")) else sum(valores) / len(valores)
    umbral = float(p["umbral"])
    cumple = total >= umbral
    return ("cumple" if cumple else "no cumple"), f"observado {total:g} frente a umbral {umbral:g}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tenant", required=True)
    args = ap.parse_args()
    tdir = TENANTS / args.tenant
    if not tdir.is_dir():
        sys.exit(f"No existe el tenant {args.tenant}")

    # 1. Integridad de los registros
    errores = []
    for nombre in ["hipotesis.csv", "predicciones.csv", "resultados.csv", "relaciones.csv",
                   "referencias/referencia_nicho.csv", "referencias/evidencia_externa.csv",
                   "referencias/busqueda_web_2026-11-09.csv", "ajuste/aprobaciones.csv"]:
        errores += validar_csv(tdir / nombre)

    hipotesis = leer(tdir / "hipotesis.csv")
    predicciones = leer(tdir / "predicciones.csv")
    resultados = leer(tdir / "resultados.csv")
    referencia = leer(sorted((tdir / "referencias").glob("referencia_nicho*.csv"))[-1])
    evidencia = leer(tdir / "referencias" / "evidencia_externa.csv")
    relaciones = leer(tdir / "relaciones.csv")
    aprobaciones = leer(tdir / "ajuste" / "aprobaciones.csv")
    version = json.loads((tdir / "ajuste" / "version.json").read_text(encoding="utf-8"))

    # 2. Predicciones
    estados_pred = []
    for p in predicciones:
        estado, detalle = evaluar_prediccion(p, resultados)
        estados_pred.append((p, estado, detalle))

    # 3. Proporción observada en SERP (matriz de noviembre) con intervalo de Wilson
    obs_path = next(tdir.glob("observaciones_google_*.csv"))
    obs = leer(obs_path)
    k = sum(1 for o in obs if o["rauvia_organico"] == "sí")
    n = len(obs)
    lo, hi = wilson(k, n)

    # 4. Propuestas en sombra: solo si hay resultados posteriores al registro
    propuestas = []
    if resultados:
        propuestas.append("Hay resultados posteriores: revisar predicciones y generar propuestas con evidencia.")

    # 5. Escritura de salidas
    L = ["# Calibración en sombra · " + args.tenant, "",
         f"Versión del motor: {version['version']} · estado: {version['estado']} · pesos en decisión: {version['pesos_en_decision']}",
         f"Cambios aprobados: {len(aprobaciones)}. Responsable humano: {version['responsable_humano']}. Revisión independiente: {version['revision_independiente']}.",
         "", "## Integridad de registros", ""]
    L += [f"- {e}" for e in errores] or ["- Sin errores de estructura."]

    L += ["", "## Predicciones registradas (ex ante, 2026-11-09)", "",
          "| ID | Hipótesis | Métrica | Periodo | Línea base | Umbral | Estado | Detalle |",
          "|---|---|---|---|---|---|---|---|"]
    for p, estado, detalle in estados_pred:
        L.append(f"| {p['id']} | {p['hipotesis']} | {p['metrica']} | {p['periodo']} | {p['baseline_valor']} | {p['umbral']} | {estado} | {detalle} |")

    L += ["", "## Hipótesis", "", "| ID | Nicho | Indicador | Estado | Refutación |", "|---|---|---|---|---|"]
    for h in hipotesis:
        L.append(f"| {h['id']} | {h['nicho']} | {h['indicador']} | {h['estado']} | {h['refutacion']} |")

    L += ["", "## Referencias por nicho (priors)", ""]
    estados_ref = {}
    for r in referencia:
        estados_ref[r["estado"]] = estados_ref.get(r["estado"], 0) + 1
    L += [f"- Filas: {len(referencia)}. Por estado: {estados_ref}. Peso en decisión: {sum(float(r['peso_en_decision']) for r in referencia):g}.",
          "- Todas son prior uniforme (Beta(1,1)) sin observaciones. Los proxies son definiciones de trabajo, no los constructos de AETHRYON.", ""]

    L += ["## Proporción de RAUVIA en SERP (matriz de noviembre)", "",
          f"- {k} de {n} consultas con RAUVIA en resultados orgánicos (páginas 1 a 3). Intervalo de Wilson 95%: [{lo:.2f}, {hi:.2f}].",
          "- Tamaño pequeño: el intervalo es amplio y no debe leerse como tasa estable.", ""]

    L += ["## Evidencia externa", "", "| ID | Fuente | Calidad | Uso permitido |", "|---|---|---|---|"]
    for e in evidencia:
        L.append(f"| {e['id']} | {e['fuente']} | {e['calidad']} | {e['uso_permitido']} |")

    L += ["", "## Relaciones", "", "| Intención | ICP | Pieza | Landing plan | Landing observada | Hipótesis | Predicción |", "|---|---|---|---|---|---|---|"]
    for r in relaciones:
        L.append(f"| {r['intencion_id']} | {r['icp']} | {r['pieza']} | {r['landing_plan']} | {r['landing_observada']} | {r['hipotesis']} | {r['prediccion']} |")

    L += ["", "## Estado del ciclo", "",
          "- Referencias guardadas, hipótesis abiertas y predicciones registradas antes de observar.",
          "- Predicciones pendientes: " + str(sum(1 for _, e, _ in estados_pred if e == "pendiente")) + " de " + str(len(estados_pred)) + ".",
          "- Propuestas de cambio: " + ("ninguna" if not propuestas else "; ".join(propuestas)) + "."]
    (tdir / "salidas" / "calibracion.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    P = ["# Propuestas en sombra · " + args.tenant, "",
         "Las propuestas no entran en vigor sin fila aprobada en ajuste/aprobaciones.csv.", ""]
    P += [f"- {p}" for p in propuestas] or ["- Sin propuestas: no hay observaciones posteriores al registro."]
    (tdir / "salidas" / "propuestas.md").write_text("\n".join(P) + "\n", encoding="utf-8")

    # Relaciones nicho ↔ proxies ↔ hipótesis con los valores de la referencia vigente
    ref_idx = {(r["proxy"], r["nicho"]): r for r in referencia}
    hip_por_nicho = {"ICP1": ["H-N03"], "ICP2": ["H-N01"], "ICP4": ["H-N04"], "MEDICO": ["H-N02"], "transversal": ["H-N05", "H-N06"]}
    RI = ["# Relaciones nicho ↔ indicadores ↔ hipótesis · " + args.tenant, "",
          f"Referencia vigente: {sorted((tdir / 'referencias').glob('referencia_nicho*.csv'))[-1].name}", "",
          "| Nicho | Proxy | Valor | Intervalo | Estado | Hipótesis |", "|---|---|---|---|---|---|"]
    for nicho in ["ICP1", "ICP2", "ICP3", "ICP4", "MEDICO", "transversal"]:
        hs = ", ".join(hip_por_nicho.get(nicho, [])) or "sin hipótesis"
        for proxy in ["prox_NOX", "prox_CONV", "prox_TYCHE", "prox_CIV"]:
            r = ref_idx.get((proxy, nicho))
            if r is None:
                continue
            valor = "U" if r["estado"].startswith("U") else r["valor_punto"]
            RI.append(f"| {nicho} | {proxy} | {valor} | {r['intervalo_inf']}–{r['intervalo_sup']} | {r['estado']} | {hs} |")
    (tdir / "salidas" / "relaciones_indicadores.md").write_text("\n".join(RI) + "\n", encoding="utf-8")

    print(f"Predicciones: {len(estados_pred)} ({sum(1 for _, e, _ in estados_pred if e == 'pendiente')} pendientes). "
          f"Hipótesis abiertas: {sum(1 for h in hipotesis if h['estado'] == 'abierta')}. "
          f"Errores de estructura: {len(errores)}.")
    print(f"SERP: {k}/{n}, Wilson 95% [{lo:.2f}, {hi:.2f}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
