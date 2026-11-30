#!/usr/bin/env python3
"""telemetria_uso.py v0.1.0 (sombra). Agrega tokens por turno desde transcripts de Claude Code.
Solo lectura, sin red, sin contenido: emite métricas, nunca texto. Dato faltante = None (unknown)."""
import argparse, csv, json, os, sys, glob
CLAVES = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")

class FormatoInesperado(Exception):
    pass

def _rutas_tool(msg, raiz):
    """Primer segmento relativo a la raíz de la bóveda de cada ruta tocada; solo el nombre de carpeta."""
    out = set()
    c = msg.get("content")
    if isinstance(c, list):
        for b in c:
            if isinstance(b, dict) and b.get("type") == "tool_use":
                inp = b.get("input") or {}
                p = inp.get("file_path") or inp.get("path")
                if isinstance(p, str) and raiz and p.startswith(raiz.rstrip("/") + "/"):
                    out.add(p[len(raiz.rstrip("/")) + 1:].split("/")[0])
    return out

def leer(ruta, raiz=""):
    """Devuelve (turnos, resumen_costo). Una fila por turno; deduplica por requestId (se queda con la última línea)."""
    solicitudes = {}   # requestId -> dict
    orden = []
    turno_actual = None
    resumen = None
    n_usage = 0
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            try:
                o = json.loads(linea)
            except ValueError:
                continue
            if o.get("type") == "user" and o.get("promptId") and o.get("promptId") != turno_actual:
                turno_actual = o["promptId"]
            if "totalCostUSD" in o:
                resumen = {k: o.get(k) for k in ("totalCostUSD", "modelUsage")}
            m = o.get("message")
            if o.get("type") == "assistant" and isinstance(m, dict) and m.get("usage"):
                u = m["usage"]
                n_usage += 1
                faltan = [k for k in CLAVES if k not in u]
                if faltan or not o.get("requestId"):
                    raise FormatoInesperado("usage sin %s o sin requestId" % (faltan or "requestId"))
                rid = o["requestId"]
                if rid not in solicitudes:
                    orden.append(rid)
                prev = solicitudes.get(rid, {})
                solicitudes[rid] = {
                    "turno": turno_actual or "sin-turno", "sesion": o.get("sessionId"), "ts": o.get("timestamp"),
                    "modelo": m.get("model"), "esfuerzo": o.get("effort"), "sidechain": bool(o.get("isSidechain")),
                    "skill": o.get("attributionSkill") or prev.get("skill"),
                    "mcp": o.get("attributionMcpServer") or prev.get("mcp"),
                    "ambitos": prev.get("ambitos", set()) | _rutas_tool(m, raiz),
                    **{k: u[k] for k in CLAVES},
                }
    turnos = {}
    for rid in orden:
        s = solicitudes[rid]
        t = turnos.setdefault((s["sesion"], s["turno"]), {
            "sesion": s["sesion"], "turno": s["turno"], "inicio": s["ts"], "llamadas": 0, "llamadas_subagente": 0,
            "modelos": {}, "skills": set(), "mcp": set(), "ambitos": set(),
            **{k: 0 for k in CLAVES}})
        t["llamadas"] += 1
        t["llamadas_subagente"] += s["sidechain"]
        t["modelos"][s["modelo"]] = t["modelos"].get(s["modelo"], 0) + 1
        if s["skill"]: t["skills"].add(s["skill"])
        if s["mcp"]: t["mcp"].add(s["mcp"])
        t["ambitos"] |= s["ambitos"]
        for k in CLAVES: t[k] += s[k]
    return list(turnos.values()), resumen, n_usage, len(orden)

CABECERA = ["sesion", "turno", "inicio", "llamadas", "llamadas_subagente", "modelos", "skills", "mcp", "ambitos",
            "entrada_nueva", "cache_creacion", "cache_lectura", "salida"]

def _fila(t):
    return [t["sesion"], t["turno"], t["inicio"], t["llamadas"], t["llamadas_subagente"],
            ";".join("%s:%d" % kv for kv in sorted(t["modelos"].items())), ";".join(sorted(t["skills"])),
            ";".join(sorted(t["mcp"])), ";".join(sorted(t["ambitos"])),
            t[CLAVES[0]], t[CLAVES[1]], t[CLAVES[2]], t[CLAVES[3]]]

def upsert_csv(turnos, destino):
    """Idempotente: reemplaza filas con la misma (sesion, turno) y agrega las nuevas. Escritura atómica."""
    filas = {}
    if os.path.exists(destino):
        with open(destino, newline="", encoding="utf-8") as f:
            r = csv.reader(f); next(r, None)
            for fila in r:
                if len(fila) == len(CABECERA): filas[(fila[0], fila[1])] = fila
    for t in turnos:
        filas[(str(t["sesion"]), str(t["turno"]))] = [str(x) for x in _fila(t)]
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
    tmp = destino + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(CABECERA)
        for k in sorted(filas, key=lambda k: (filas[k][2], k)): w.writerow(filas[k])
    os.replace(tmp, destino)

def hook(stdin_texto, destino, raiz, bitacora):
    """Se invoca al terminar cada turno. Nunca falla ni bloquea: los errores van a la bitácora, sin contenido."""
    try:
        entrada = json.loads(stdin_texto or "{}")
        ruta = entrada.get("transcript_path")
        if not ruta or not os.path.exists(ruta):
            raise FileNotFoundError("sin transcript_path legible")
        turnos, *_ = leer(ruta, raiz)
        upsert_csv(turnos, destino)
    except Exception as e:  # noqa: BLE001
        try:
            with open(bitacora, "a", encoding="utf-8") as f:
                f.write("%s %s\n" % (type(e).__name__, str(e)[:200]))
        except OSError:
            pass
    return 0

def totales(turnos):
    return {k: sum(t[k] for t in turnos) for k in CLAVES}

def escribir_csv(turnos, destino):
    with open(destino, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(CABECERA)
        for t in turnos: w.writerow(_fila(t))

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["hook"]:
        aqui = os.path.dirname(os.path.abspath(__file__))
        raiz = os.path.abspath(os.path.join(aqui, "..", "..", ".."))
        dest = os.path.join(aqui, "telemetria", "uso_por_turno.csv")
        sys.exit(hook(sys.stdin.read(), dest, raiz, os.path.join(aqui, "telemetria", "errores.log")))
    ap = argparse.ArgumentParser(description="Tokens por turno desde transcripts (solo lectura, sin contenido).")
    ap.add_argument("transcripts", nargs="+"); ap.add_argument("--raiz", default=""); ap.add_argument("--csv")
    a = ap.parse_args(argv)
    todos = []
    for patron in a.transcripts:
        for ruta in sorted(glob.glob(patron)):
            turnos, resumen, n_lineas, n_sol = leer(ruta, a.raiz)
            tot = totales(turnos)
            print("%s: %d turnos, %d solicitudes (%d líneas con usage, duplicados %d)" % (os.path.basename(ruta)[:8], len(turnos), n_sol, n_lineas, n_lineas - n_sol))
            print("  entrada nueva %d · cache creación %d · cache lectura %d · salida %d" % tuple(tot[k] for k in CLAVES))
            if resumen and resumen.get("modelUsage"):
                mu = resumen["modelUsage"]
                r = {k: sum(v.get(k, 0) for v in mu.values()) for k in ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens")}
                print("  resumen del arnés: entrada %d · cache creación %d · cache lectura %d · salida %d · costo USD %s" % (r["inputTokens"], r["cacheCreationInputTokens"], r["cacheReadInputTokens"], r["outputTokens"], resumen.get("totalCostUSD")))
            else:
                print("  resumen del arnés: unknown (la sesión no trae costo total)")
            todos += turnos
    if a.csv: escribir_csv(todos, a.csv)

if __name__ == "__main__":
    try:
        main()
    except FormatoInesperado as e:
        sys.exit("FORMATO INESPERADO: %s. No se reporta ninguna cifra." % e)
