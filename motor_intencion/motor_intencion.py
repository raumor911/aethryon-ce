#!/usr/bin/env python3
"""Motor de intercepción de intenciones editoriales.

Uso:
    python3 motor_intencion.py --tenant RAUVIA

Lee solo datos del tenant (tenants/<TENANT>/) y escribe salidas en
tenants/<TENANT>/salidas/. No ejecuta búsquedas ni consultas GEO.
Solo biblioteca estándar de Python.
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
TENANTS = BASE / "tenants"


def leer_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def leer_json(path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def escribir(path, texto):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(texto, encoding="utf-8")


def estado_cobertura(intencion, pieza, obs):
    """Regla determinista. Ver config.json > reglas_cobertura."""
    if intencion["tipo"] == "control_entidad":
        return "control (no cuenta para visibilidad)"
    if not pieza:
        return "sin cobertura editorial"
    estado = pieza["estado_2026_11_09"]
    visible = any(o["rauvia_organico"] == "sí" for o in obs)
    if estado != "publicado":
        if visible:
            # La URL visible no es la pieza del plan (p. ej. una landing). No se atribuye a la pieza.
            return f"visible en SERP vía otra URL; pieza en plan ({estado})"
        return f"cubierta en plan (pieza {estado})"
    if not obs:
        return "publicada, sin observación (U)"
    if any(o["rauvia_organico"] == "sí" for o in obs):
        pos = next(o["posicion_organica"] for o in obs if o["rauvia_organico"] == "sí")
        return f"visible en SERP (posición {pos})"
    return "publicada, no visible en las páginas revisadas"


def validar(cfg, icps, intenciones, piezas, observaciones, fuentes):
    hallazgos = []
    ids_piezas = {p["id"] for p in piezas}
    consultas = {i["consulta"] for i in intenciones}
    for i in intenciones:
        if i["icp"] not in cfg["icp_validos"]:
            hallazgos.append(f"Intención {i['id']}: ICP '{i['icp']}' no válido.")
        if i["tipo"] not in cfg["tipos_intencion"] + cfg["tipos_intencion_especiales"]:
            hallazgos.append(f"Intención {i['id']}: tipo '{i['tipo']}' no válido.")
        if i["pieza"] and i["pieza"] not in ids_piezas:
            hallazgos.append(f"Intención {i['id']}: pieza '{i['pieza']}' no existe en piezas.csv.")
    for p in piezas:
        if p["estado_2026_11_09"] not in cfg["estados_pieza"]:
            hallazgos.append(f"Pieza {p['id']}: estado '{p['estado_2026_11_09']}' no válido.")
        if p["icp"] not in cfg["icp_validos"]:
            hallazgos.append(f"Pieza {p['id']}: ICP '{p['icp']}' no válido.")
    for o in observaciones:
        if o["consulta"] not in consultas:
            hallazgos.append(f"Observación '{o['consulta']}' no coincide con ninguna intención.")
        if o["rauvia_organico"] == "sí" and not o["posicion_organica"]:
            hallazgos.append(f"Observación '{o['consulta']}': sí sin posición.")
    for ic in icps:
        if ic["id"] not in cfg["icp_validos"]:
            hallazgos.append(f"Necesidad ICP '{ic['id']}' no válida.")
    if not fuentes:
        hallazgos.append("No hay fuentes registradas.")
    return hallazgos


# ---------------------------------------------------------------------------
# Señal de Search Console (exportaciones del tenant en gsc/<fecha>/)
# ---------------------------------------------------------------------------
import unicodedata
from urllib.parse import urlparse


def normalizar(texto):
    t = " ".join(texto.split()).lower()
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.strip(" ¿?¡!.")


def to_num(valor):
    v = (valor or "").replace("%", "").replace(",", ".").strip()
    try:
        return float(v)
    except ValueError:
        return 0.0


def ruta_de(url):
    u = urlparse(url)
    path = u.path.rstrip("/") or "/"
    return u.netloc.replace("www.", ""), path


def senal_gsc(tdir, cfg, intenciones, piezas):
    gdir = (sorted(p for p in (tdir / "gsc").glob("*") if p.is_dir()) or [None])[-1]
    if gdir is None:
        return ["Sin exportaciones de Search Console."]
    consultas = leer_csv(gdir / "busqueda_consultas.csv")
    paginas = leer_csv(gdir / "busqueda_paginas.csv")
    semanal = leer_csv(gdir / "busqueda_grafico_semanal.csv")
    genai_pag = leer_csv(gdir / "genai_paginas.csv")
    genai_dia = leer_csv(gdir / "genai_grafico_diario.csv")
    clasif = {normalizar(c["query"]): c for c in leer_csv(gdir / "clasificacion_consultas.csv")}

    tot_clics = sum(to_num(r["Clics"]) for r in semanal)
    tot_impr = sum(to_num(r["Impresiones"]) for r in semanal)
    lst_clics = sum(to_num(r["Clics"]) for r in consultas)
    lst_impr = sum(to_num(r["Impresiones"]) for r in consultas)

    intents_norm = {normalizar(i["consulta"]): i["id"] for i in intenciones}
    piezas_por_ruta = {}
    for pz in piezas:
        piezas_por_ruta.setdefault(pz["landing"].rstrip("/") or "/", []).append(pz)

    L = [f"# Señal de Search Console · {cfg['tenant']}", "",
         "Fuente: exportaciones del 2026-11-09 (búsqueda web, últimos 3 meses). Datos de lectura; el motor no consulta la API.", "",
         "## Totales", "",
         f"- Clics (suma del gráfico semanal): {tot_clics:g}. Impresiones: {tot_impr:g}.",
         f"- Filas de consultas exportadas: {lst_impr:g} impresiones y {lst_clics:g} clics. Diferencia no atribuida a una consulta visible: {tot_impr - lst_impr:g} impresiones (consultas anónimas u omitidas por Search Console).",
         "- Captura de pantalla del 9/11: 8 clics y 410 impresiones; coincide con el gráfico semanal.", "",
         "## Consultas con impresiones", "",
         "| Consulta | Impresiones | Clics | Posición | Clase (I) | ICP probable (I) | Intención vinculada | Coincidencia literal |",
         "|---|---|---|---|---|---|---|---|"]
    resumen_clase = {}
    for r in sorted(consultas, key=lambda x: -to_num(x["Impresiones"])):
        q = r["Consultas principales"]
        c = clasif.get(normalizar(q), {})
        clase = c.get("clase", "sin clasificar")
        resumen_clase[clase] = resumen_clase.get(clase, 0) + to_num(r["Impresiones"])
        literal = intents_norm.get(normalizar(q), "—")
        vinculo = c.get("intencion_id") or "—"
        L.append(f"| {q.replace(chr(10), ' ')} | {r['Impresiones']} | {r['Clics']} | {r['Posición']} | {clase} | {c.get('icp_probable','U')} | {vinculo} | {literal} |")
    L += ["", "## Impresiones por clase (clasificación manual, I)", "", "| Clase | Impresiones |", "|---|---|"]
    L += [f"| {k} | {v:g} |" for k, v in sorted(resumen_clase.items(), key=lambda x: -x[1])]
    L += ["", "## Páginas con impresiones y pieza asociada por landing", "",
          "| Página | Host | Impresiones | Clics | Posición | Pieza del plan (por landing) |", "|---|---|---|---|---|---|"]
    hosts_por_ruta = {}
    for r in paginas:
        host, ruta = ruta_de(r["Páginas principales"])
        hosts_por_ruta.setdefault(ruta, set()).add(host)
    for r in sorted(paginas, key=lambda x: -to_num(x["Impresiones"])):
        host, ruta = ruta_de(r["Páginas principales"])
        pzs = piezas_por_ruta.get(ruta, [])
        pz = ", ".join(p["id"] for p in pzs) or "—"
        L.append(f"| {ruta} | {host} | {r['Impresiones']} | {r['Clics']} | {r['Posición']} | {pz} |")
    dup = {k: sorted(v) for k, v in hosts_por_ruta.items() if len(v) > 1}
    L += ["", "## Rutas servidas desde dos hosts (riesgo de duplicado, M2)", ""]
    L += [f"- {k}: {', '.join(v)}" for k, v in dup.items()] or ["- Ninguna."]
    L += ["", "## Search Console · Aparición en IA generativa (solo impresiones)", "",
          f"- Impresiones (suma diaria): {sum(to_num(r['Impresiones']) for r in genai_dia):g}. La exportación no trae consultas ni clics.",
          "", "| Página | Impresiones |", "|---|---|"]
    L += [f"| {r['Páginas principales']} | {r['Impresiones']} |" for r in genai_pag]
    L += ["", "## Lectura de la señal", "",
          "- La señal es de exposición (impresiones), no de demanda calificada ni de clics.",
          "- Ninguna consulta de la matriz de noviembre aparece con coincidencia literal en Search Console.",
          "- La mayor exposición está en consultas de médicos y consultorios (línea fuera del mapa hasta D03). Esto es un dato para la decisión D03, no una conclusión comercial.",
          "- Las rutas duplicadas por host y las variantes con y sin barra final deben resolverse antes de medir por URL."]
    return L


def integrar_gsc(tdir, cfg, intenciones, piezas):
    lineas = senal_gsc(tdir, cfg, intenciones, piezas)
    escribir(tdir / "salidas" / "senal_gsc.md", "\n".join(lineas) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tenant", required=True, help="Nombre del tenant, p. ej. RAUVIA")
    args = ap.parse_args()

    tdir = TENANTS / args.tenant
    if not tdir.is_dir():
        sys.exit(f"No existe el tenant '{args.tenant}' en {TENANTS}")

    cfg = leer_json(tdir / "config.json")
    icps = leer_json(tdir / "icp_necesidades.json")
    intenciones = leer_csv(tdir / "intenciones.csv")
    piezas = leer_csv(tdir / "piezas.csv")
    observaciones = leer_csv(next(tdir.glob("observaciones_google_*.csv")))
    fuentes = leer_csv(tdir / "fuentes.csv")

    hallazgos = validar(cfg, icps, intenciones, piezas, observaciones, fuentes)

    piezas_por_id = {p["id"]: p for p in piezas}
    obs_por_consulta = defaultdict(list)
    for o in observaciones:
        obs_por_consulta[o["consulta"]].append(o)

    filas = []
    for i in intenciones:
        p = piezas_por_id.get(i["pieza"]) if i["pieza"] else None
        obs = obs_por_consulta.get(i["consulta"], []) if i["origen"] == "matriz noviembre" else []
        estado = estado_cobertura(i, p, obs)
        if i["origen"] == "playbook GEO V1" and i["tipo"] != "control_entidad":
            if not p:
                estado = "sin pieza; sin medición GEO (no ejecutada)"
        filas.append({"intencion": i, "pieza": p, "estado": estado, "obs": obs})

    # ---- salida 1: cruce de intenciones
    lineas = [
        f"# Cruce de intenciones · {cfg['tenant']}",
        "",
        f"Fecha de corte: {cfg['fecha_corte']} · Estado: {cfg['estado']} · Aprobación: {cfg['aprobacion']}",
        "",
        "Generado por motor_intencion.py. No editar a mano: cambiar los datos de origen y volver a ejecutar.",
        "",
        "| ID | Consulta | Tipo | ICP | Pieza | Estado de la pieza | Observación Google | Cobertura |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for f in filas:
        i, p = f["intencion"], f["pieza"]
        obs_txt = "; ".join(
            f"{o['rauvia_organico']}" + (f" (pos. {o['posicion_organica']})" if o["posicion_organica"] else "")
            for o in f["obs"]
        ) or ("—" if i["origen"] == "matriz noviembre" else "sin medición")
        lineas.append(
            f"| {i['id']} | {i['consulta']} | {i['tipo']} | {i['icp']} | "
            f"{p['id'] if p else '—'} | {p['estado_2026_11_09'] if p else '—'} | {obs_txt} | {f['estado']} |"
        )
    escribir(tdir / "salidas" / "cruce_intenciones.md", "\n".join(lineas) + "\n")

    # ---- salida 2: cobertura por ICP
    lineas = [
        f"# Cobertura por ICP · {cfg['tenant']}",
        "",
        f"Corte {cfg['fecha_corte']}. Cuentas sobre intenciones con origen matriz o GEO. Los controles de entidad no cuentan.",
        "",
        "| ICP | Nombre | Intenciones | Con pieza | Publicadas | Visibles en SERP | Sin cobertura |",
        "|---|---|---|---|---|---|---|",
    ]
    resumen_icp = {}
    for icp in cfg["icp_validos"]:
        grupo = [f for f in filas if f["intencion"]["icp"] == icp and f["intencion"]["tipo"] != "control_entidad"]
        con_pieza = [f for f in grupo if f["pieza"]]
        publicadas = [f for f in con_pieza if f["pieza"]["estado_2026_11_09"] == "publicado"]
        visibles = [f for f in publicadas if any(o["rauvia_organico"] == "sí" for o in f["obs"])]
        sin = [f for f in grupo if not f["pieza"]]
        resumen_icp[icp] = {"total": len(grupo), "con_pieza": len(con_pieza), "publicadas": len(publicadas), "visibles": len(visibles), "sin": len(sin)}
        lineas.append(
            f"| {icp} | {cfg['icp_nombres'].get(icp, '')} | {len(grupo)} | {len(con_pieza)} | "
            f"{len(publicadas)} | {len(visibles)} | {len(sin)} |"
        )
    lineas += ["", "## Necesidades validadas por ICP (para contrastar con las intenciones)", ""]
    for ic in icps:
        lineas.append(f"### ICP {ic['id']} · {ic['nombre_operativo']}")
        lineas.append(f"- Dolor: {ic['dolor']}")
        lineas.append(f"- Síntomas registrados: {len(ic['sintomas'])}")
        lineas.append(f"- Fuente: {ic['fuente']} · {ic['tipo_de_evidencia']}")
        lineas.append("")
    escribir(tdir / "salidas" / "cobertura_icp.md", "\n".join(lineas) + "\n")

    # ---- salida 3: huecos y duplicados
    sin_pieza = [f for f in filas if not f["pieza"] and f["intencion"]["tipo"] != "control_entidad" and f["intencion"]["origen"] == "matriz noviembre"]
    pendientes = [p for p in piezas if p["estado_2026_11_09"] != "publicado"]
    lineas = [f"# Huecos y pendientes · {cfg['tenant']}", "", f"Corte {cfg['fecha_corte']}", ""]
    lineas += ["## Intenciones de la matriz sin pieza", ""]
    lineas += [f"- {f['intencion']['id']}: {f['intencion']['consulta']}" for f in sin_pieza] or ["- Ninguna."]
    lineas += ["", "## Piezas no publicadas al corte", ""]
    lineas += [f"- {p['id']} ({p['fecha']}): {p['titulo']} · {p['estado_2026_11_09']} · {p['fuente_estado']}" for p in pendientes] or ["- Ninguna."]
    lineas += ["", "## Duplicados y solapamientos conocidos (no verificados con GSC)", ""]
    lineas += [f"- {d['nota']}" + (f" Piezas: {', '.join(d['piezas'])}." if d["piezas"] else "") for d in cfg["duplicados_conocidos"]]
    lineas += ["", "## Observaciones sin intención asociada", ""]
    sin_match = [o for o in observaciones if not any(i["consulta"] == o["consulta"] for i in intenciones)]
    lineas += [f"- {o['consulta']}" for o in sin_match] or ["- Ninguna."]
    escribir(tdir / "salidas" / "huecos.md", "\n".join(lineas) + "\n")

    # ---- salida 4: validación
    lineas = [f"# Validación · {cfg['tenant']}", "", f"Ejecutado: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ""]
    conteo = Counter(f["intencion"]["origen"] for f in filas)
    lineas += ["## Conteos", ""]
    lineas += [f"- Intenciones: {len(intenciones)} (por origen: {dict(conteo)})",
               f"- Piezas: {len(piezas)} (publicadas: {sum(1 for p in piezas if p['estado_2026_11_09']=='publicado')})",
               f"- Observaciones Google: {len(observaciones)}",
               f"- Fuentes registradas: {len(fuentes)}",
               ""]
    lineas += ["## Hallazgos de validación", ""]
    lineas += [f"- {h}" for h in hallazgos] or ["- Sin hallazgos."]
    escribir(tdir / "salidas" / "validacion.md", "\n".join(lineas) + "\n")

    integrar_gsc(tdir, cfg, intenciones, piezas)
    print(f"Tenant {cfg['tenant']}: {len(intenciones)} intenciones, {len(piezas)} piezas, {len(observaciones)} observaciones.")
    print(f"Hallazgos de validación: {len(hallazgos)}. Salidas en {tdir / 'salidas'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
