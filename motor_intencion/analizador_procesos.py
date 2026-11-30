#!/usr/bin/env python3
"""Analizador de procesos (versión de trabajo 0.1, en sombra).

Uso:
    python3 analizador_procesos.py --tenant RAUVIA                 # todos los procesos del tenant
    python3 analizador_procesos.py --tenant RAUVIA --proceso X     # uno solo
    python3 analizador_procesos.py --ruta casos/caso-02-proceso-sintetico   # carpeta suelta (pruebas)

Lee un registro de eventos (eventos.csv) y, si existe, la definición declarada del proceso
(definicion.json). Describe el proceso como ocurrió: tiempo de ciclo, espera y trabajo por
actividad, retrabajo, variantes, conformidad con la secuencia declarada, restricción
(cuello de botella) con su estabilidad y actividades candidatas a revisar con ORDARYON.

Reglas heredadas de la calibración v0.4:
- Un dato faltante es unknown, no cero. Un evento sin inicio o fin no entra a los tiempos.
- Los eventos de tipo U no entran a los tiempos. Los I y R entran y se reporta su proporción.
- Las tasas se reportan con intervalo (Beta con prior de Jeffreys), no como punto.
- La restricción se reporta con su estabilidad por remuestreo con semilla registrada.
- Los umbrales de este archivo son hipótesis iniciales. No se cambian sin aprobación.
- La salida propone; no decide ni autoriza. No imprime ejecutores, solo tipo de ejecutor.

Entrada  tenants/<T>/procesos/<proceso>/eventos.csv
         columnas: caso, actividad, inicio, fin, ejecutor, tipo_ejecutor, resultado, tipo, fuente
         definicion.json (opcional): nombre, objetivo, secuencia[], decisiones_humanas[], sintetico
         inicio y fin en ISO (2026-11-10T09:30); tipo_ejecutor: humano | agente | sistema;
         resultado: ok | retrabajo | bloqueado; tipo: O | I | R | U
Salida   tenants/<T>/salidas/proceso_<proceso>.md y .json
"""
import argparse
import csv
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
VERSION = "0.1.0"
SEMILLA = 20261110
REMUESTREOS = 2000
# Hipótesis iniciales (calibrables solo con acta de aprobación)
MIN_CASOS_PRELIMINAR = 5
MIN_CASOS_UTILIZABLE = 20
CAND_MIN_EVENTOS = 10
CAND_MIN_HUMANO = 0.80
CAND_MAX_RETRABAJO_P95 = 0.20
CAND_MAX_DISPERSION = 0.50
COLUMNAS = ["caso", "actividad", "inicio", "fin", "ejecutor", "tipo_ejecutor", "resultado", "tipo", "fuente"]


def fecha(txt):
    txt = (txt or "").strip()
    if not txt:
        return None
    try:
        return datetime.fromisoformat(txt)
    except ValueError:
        return None


def horas(delta):
    return delta.total_seconds() / 3600.0


def mediana(xs):
    return statistics.median(xs) if xs else None


def dispersion(xs):
    """Rango intercuartílico entre mediana. None si no hay base."""
    if len(xs) < 4:
        return None
    q = statistics.quantiles(xs, n=4)
    m = statistics.median(xs)
    return (q[2] - q[0]) / m if m > 0 else None


def intervalo_tasa(k, n, rng):
    """Media e intervalo del 90% de Beta(k+0.5, n-k+0.5). None si n = 0."""
    if n == 0:
        return None
    m = sorted(rng.betavariate(k + 0.5, n - k + 0.5) for _ in range(4000))
    return {"k": k, "n": n, "media": (k + 0.5) / (n + 1), "p5": m[200], "p95": m[3799]}


def leer(pdir):
    ruta = pdir / "eventos.csv"
    with ruta.open(encoding="utf-8-sig", newline="") as fh:
        lector = csv.DictReader(fh)
        faltan = [c for c in ("caso", "actividad", "inicio", "fin") if c not in (lector.fieldnames or [])]
        if faltan:
            raise SystemExit(f"{ruta}: faltan columnas obligatorias: {', '.join(faltan)}")
        filas = [{c: (r.get(c) or "").strip() for c in COLUMNAS} for r in lector]
    definicion = {}
    if (pdir / "definicion.json").exists():
        definicion = json.loads((pdir / "definicion.json").read_text(encoding="utf-8"))
    return filas, definicion


def tiempos_por_caso(eventos):
    """Devuelve, por caso, la lista ordenada de eventos con tiempos utilizables."""
    casos = defaultdict(list)
    for e in eventos:
        casos[e["caso"]].append(e)
    for evs in casos.values():
        evs.sort(key=lambda e: (e["_ini"] is None, e["_ini"] or datetime.min))
    return casos


def medir(casos):
    """Trabajo y espera por actividad, y ciclo por caso. Solo con tiempos conocidos."""
    trabajo, espera, ciclo = defaultdict(list), defaultdict(list), {}
    for cid, evs in casos.items():
        previo_fin = None
        completo = True
        for e in evs:
            if not e["_usable"]:
                completo = False
                previo_fin = None
                continue
            trabajo[e["actividad"]].append(horas(e["_fin"] - e["_ini"]))
            if previo_fin is not None and e["_ini"] >= previo_fin:
                espera[e["actividad"]].append(horas(e["_ini"] - previo_fin))
            previo_fin = max(previo_fin, e["_fin"]) if previo_fin else e["_fin"]
        if completo and evs:
            ciclo[cid] = horas(max(e["_fin"] for e in evs) - min(e["_ini"] for e in evs))
    return trabajo, espera, ciclo


def carga(trabajo, espera):
    """Horas medianas (espera + trabajo) por ocurrencia de cada actividad."""
    return {a: (mediana(espera.get(a, [])) or 0.0) + (mediana(trabajo[a]) or 0.0) for a in trabajo}


def analizar(pdir, salida_dir, etiqueta):
    filas, definicion = leer(pdir)
    rng = random.Random(SEMILLA)
    eventos = []
    for f in filas:
        if not f["caso"] or not f["actividad"]:
            continue
        f["_ini"], f["_fin"] = fecha(f["inicio"]), fecha(f["fin"])
        f["tipo"] = (f["tipo"] or "U").upper()
        f["_usable"] = bool(f["_ini"] and f["_fin"] and f["_fin"] >= f["_ini"] and f["tipo"] != "U")
        eventos.append(f)
    if not eventos:
        return None

    casos = tiempos_por_caso(eventos)
    n_casos = len(casos)
    trabajo, espera, ciclo = medir(casos)
    cargas = carga(trabajo, espera)
    total_carga = sum(cargas.values())

    # Retrabajo: marcado como tal o repetición de la actividad dentro del caso
    n_act, k_ret, humano, con_ejecutor = Counter(), Counter(), Counter(), Counter()
    for evs in casos.values():
        vistas = set()
        for e in evs:
            a = e["actividad"]
            n_act[a] += 1
            if e["resultado"].lower() == "retrabajo" or a in vistas:
                k_ret[a] += 1
            vistas.add(a)
            if e["tipo_ejecutor"]:
                con_ejecutor[a] += 1
                if e["tipo_ejecutor"].lower() == "humano":
                    humano[a] += 1

    # Estabilidad de la restricción: remuestreo de casos
    primero = Counter()
    ids = list(casos)
    validos = 0
    for _ in range(REMUESTREOS):
        muestra = {i: casos[c] for i, c in enumerate(rng.choices(ids, k=len(ids)))}
        t, w, _c = medir(muestra)
        cg = carga(t, w)
        if cg:
            primero[max(sorted(cg), key=lambda a: cg[a])] += 1
            validos += 1

    reservadas = set(definicion.get("decisiones_humanas") or [])
    actividades = []
    for a in sorted(n_act, key=lambda x: -cargas.get(x, -1)):
        tasa = intervalo_tasa(k_ret[a], n_act[a], rng)
        disp = dispersion(trabajo.get(a, []))
        frac_h = humano[a] / con_ejecutor[a] if con_ejecutor[a] else None
        candidata = (a not in reservadas and n_act[a] >= CAND_MIN_EVENTOS
                     and frac_h is not None and frac_h >= CAND_MIN_HUMANO
                     and tasa["p95"] <= CAND_MAX_RETRABAJO_P95
                     and disp is not None and disp <= CAND_MAX_DISPERSION)
        actividades.append({
            "actividad": a, "eventos": n_act[a], "con_tiempo": len(trabajo.get(a, [])),
            "trabajo_mediana_h": mediana(trabajo.get(a, [])),
            "espera_mediana_h": mediana(espera.get(a, [])),
            "participacion_carga": (cargas[a] / total_carga) if a in cargas and total_carga > 0 else None,
            "p_restriccion": (primero[a] / validos) if validos else None,
            "retrabajo": tasa, "dispersion_trabajo": disp, "fraccion_humano": frac_h,
            "decision_humana": a in reservadas, "candidata_ordaryon": candidata,
        })

    variantes = Counter(" → ".join(e["actividad"] for e in evs) for evs in casos.values())
    declarada = definicion.get("secuencia") or []
    conformes = variantes.get(" → ".join(declarada), 0) if declarada else None
    tipos = Counter(e["tipo"] for e in eventos)
    ciclos = sorted(ciclo.values())
    if n_casos < MIN_CASOS_PRELIMINAR:
        suficiencia = "insuficiente: solo descriptivo"
    elif n_casos < MIN_CASOS_UTILIZABLE:
        suficiencia = "preliminar"
    else:
        suficiencia = "utilizable"

    res = {
        "version": VERSION, "proceso": etiqueta, "semilla": SEMILLA,
        "nombre": definicion.get("nombre", etiqueta), "objetivo": definicion.get("objetivo"),
        "sintetico": bool(definicion.get("sintetico", False)),
        "casos": n_casos, "eventos": len(eventos),
        "eventos_sin_tiempo_usable": sum(1 for e in eventos if not e["_usable"]),
        "tipos_evidencia": dict(tipos), "suficiencia": suficiencia,
        "ciclo_h": {"casos_medidos": len(ciclos), "mediana": mediana(ciclos),
                    "p10": ciclos[int(0.1 * (len(ciclos) - 1))] if ciclos else None,
                    "p90": ciclos[int(round(0.9 * (len(ciclos) - 1)))] if ciclos else None},
        "actividades": actividades,
        "variantes": [{"secuencia": s, "casos": c} for s, c in variantes.most_common(8)],
        "variantes_distintas": len(variantes),
        "conformidad": None if conformes is None else intervalo_tasa(conformes, n_casos, rng),
        "umbrales": {"min_casos_preliminar": MIN_CASOS_PRELIMINAR, "min_casos_utilizable": MIN_CASOS_UTILIZABLE,
                     "cand_min_eventos": CAND_MIN_EVENTOS, "cand_min_humano": CAND_MIN_HUMANO,
                     "cand_max_retrabajo_p95": CAND_MAX_RETRABAJO_P95, "cand_max_dispersion": CAND_MAX_DISPERSION},
    }
    salida_dir.mkdir(parents=True, exist_ok=True)
    (salida_dir / f"proceso_{etiqueta}.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    (salida_dir / f"proceso_{etiqueta}.md").write_text(informe(res), encoding="utf-8")
    return res


def n(x, dec=2):
    return "unknown" if x is None else f"{x:.{dec}f}"


def pct(x):
    return "unknown" if x is None else f"{100 * x:.0f}%"


def informe(r):
    L = [f"# Proceso: {r['nombre']}", ""]
    if r["sintetico"]:
        L += ["> **Datos sintéticos de prueba.** No describen ningún proceso real.", ""]
    L += [f"> Generado por `analizador_procesos.py` v{r['version']} (en sombra). Describe lo observado; "
          "no decide ni autoriza cambios. Semilla " + str(r["semilla"]) + ".", ""]
    if r["objetivo"]:
        L += [f"**Objetivo declarado:** {r['objetivo']}", ""]
    t = r["tipos_evidencia"]
    L += ["## Base de evidencia", "",
          f"- Casos: {r['casos']} · eventos: {r['eventos']} · sin tiempo utilizable: {r['eventos_sin_tiempo_usable']} (quedan unknown, no cero).",
          "- Tipo de evidencia de los eventos: " + ", ".join(f"{k} {v}" for k, v in sorted(t.items())) + ".",
          f"- Suficiencia: **{r['suficiencia']}**.", ""]
    c = r["ciclo_h"]
    L += ["## Tiempo de ciclo (horas)", "",
          f"Mediana {n(c['mediana'])} · p10 {n(c['p10'])} · p90 {n(c['p90'])} · casos medidos {c['casos_medidos']} de {r['casos']}.", ""]
    L += ["## Actividades", "",
          "| Actividad | Eventos | Trabajo (h, mediana) | Espera previa (h, mediana) | Parte de la carga | P(restricción) | Retrabajo (p5–media–p95) | Humano |",
          "|---|---|---|---|---|---|---|---|"]
    for a in r["actividades"]:
        rt = a["retrabajo"]
        L.append(f"| {a['actividad']} | {a['eventos']} | {n(a['trabajo_mediana_h'])} | {n(a['espera_mediana_h'])} | "
                 f"{pct(a['participacion_carga'])} | {pct(a['p_restriccion'])} | "
                 f"{pct(rt['p5'])}–{pct(rt['media'])}–{pct(rt['p95'])} ({rt['k']}/{rt['n']}) | {pct(a['fraccion_humano'])} |")
    L += ["", "*Parte de la carga* = espera más trabajo medianos de la actividad entre la suma de todas. "
          "*P(restricción)* = fracción de remuestreos de casos en que la actividad concentra la mayor carga.", ""]
    top = max(r["actividades"], key=lambda a: a["p_restriccion"] or 0)
    L += ["## Restricción observada", ""]
    if top["p_restriccion"] is None:
        L += ["unknown: no hay tiempos utilizables.", ""]
    else:
        firme = "estable" if top["p_restriccion"] >= 0.80 else "no estable: conviene más evidencia antes de intervenir"
        L += [f"**{top['actividad']}** concentra la mayor carga en {pct(top['p_restriccion'])} de los remuestreos ({firme}).", ""]
    L += ["## Variantes", "", f"{r['variantes_distintas']} variantes distintas. Las más frecuentes:", ""]
    L += [f"- {v['casos']} casos: {v['secuencia']}" for v in r["variantes"]]
    cf = r["conformidad"]
    L += ["", "## Conformidad con la secuencia declarada", ""]
    L += ["Sin secuencia declarada (`definicion.json`): unknown." if cf is None else
          f"{cf['k']} de {cf['n']} casos siguen la secuencia declarada (intervalo del 90%: {pct(cf['p5'])}–{pct(cf['p95'])})."]
    cands = [a["actividad"] for a in r["actividades"] if a["candidata_ordaryon"]]
    L += ["", "## Candidatas a revisar con ORDARYON", ""]
    L += [("- " + "\n- ".join(cands)) if cands else "Ninguna cumple los criterios iniciales.", "",
          "Una candidata es una propuesta de revisión, no una decisión de automatizar. "
          "Criterios iniciales (hipótesis): volumen, ejecución humana, retrabajo bajo y trabajo poco variable. "
          "Las actividades declaradas en `decisiones_humanas` nunca son candidatas"
          + (": " + ", ".join(a["actividad"] for a in r["actividades"] if a["decision_humana"]) + "." if any(a["decision_humana"] for a in r["actividades"]) else "."), ""]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tenant")
    ap.add_argument("--proceso")
    ap.add_argument("--ruta", help="carpeta suelta con eventos.csv; escribe en <ruta>/salidas")
    a = ap.parse_args()
    if a.ruta:
        pdir = Path(a.ruta)
        pdir = pdir if pdir.is_absolute() else BASE / pdir
        r = analizar(pdir, pdir / "salidas", pdir.name)
        if r is None:
            sys.exit(f"{pdir}: no hay eventos con caso y actividad")
        print(f"{r['proceso']}: {r['casos']} casos, {r['eventos']} eventos, suficiencia {r['suficiencia']}")
        return
    if not a.tenant:
        ap.error("indica --tenant o --ruta")
    tdir = BASE / "tenants" / a.tenant
    raiz = tdir / "procesos"
    dirs = [raiz / a.proceso] if a.proceso else sorted(p for p in raiz.glob("*") if (p / "eventos.csv").exists())
    if not dirs:
        print(f"Sin procesos en {raiz}. Nada que analizar.")
        return
    for pdir in dirs:
        r = analizar(pdir, tdir / "salidas", pdir.name)
        if r is None:
            print(f"{pdir.name}: registro sin eventos. Nada que analizar (unknown, no cero).")
            continue
        print(f"{r['proceso']}: {r['casos']} casos, {r['eventos']} eventos, suficiencia {r['suficiencia']}")


if __name__ == "__main__":
    sys.exit(main())
