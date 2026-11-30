#!/usr/bin/env python3
"""AETHRYON · motor de búsqueda documental y web con ingesta y ruteo (v0.1).

Diseñado para modelos pequeños: todo lo determinista ocurre aquí y el modelo recibe salidas compactas.

Subcomandos:
  indexar                      Indexa la bóveda de forma incremental (SQLite FTS5).
  buscar "texto"               Devuelve tarjetas compactas con presupuesto de tokens. --abrir ID da el fragmento completo.
  plan                         Genera consultas web desde ICP e intenciones (sin modelo).
  ingestar                     Ingresa resultados web (JSONL): deduplica, clasifica la fuente, rutea a módulos.
  paquete                      Arma el contexto mínimo de un ICP para análisis, benchmark, decisión o plan editorial.
  estado                       Índice, evidencia, colas por módulo, novedades y consumo de recursos.

Reglas: lo de un cliente no se mezcla con otro; ISEM no se indexa; un resultado web es evidencia
reportada (R) y sin leer hasta que se abra la página; el consumo (búsquedas, tokens estimados)
se registra como métrica verificable para FORGARYON. Solo biblioteca estándar de Python.
"""
import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
import time
import unicodedata
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode

BASE = Path(__file__).resolve().parent
TENANTS = BASE / "tenants"
BOVEDA = BASE.parents[2]
INDICE = BASE / "indice.nosync" / "indice.db"   # .nosync: iCloud no lo sincroniza; se puede regenerar
EXCLUIR_DIR = {".obsidian", ".claude", ".agents", ".copilot", ".git", "indice.nosync", "cache"}
MODULOS = ["NEXARYON-CI", "NEXARYON", "FORGARYON", "ELYTHERION", "KERYTHION", "TESSARYON", "SPEKTR", "ORDARYON",
           "PHENOMENA", "VYRA", "ORYON", "VAELKOR", "OBSIDIUM", "TEKTARYON", "KYBERION"]
STOP = set("a al algo ante con como cual cuando de del donde el en entre es esta este esto la las lo los mas mi no o para pero por que se si sin sobre su sus un una uno y ya le les nos me te ha han ser son fue hay muy the and for of to in".split())

# Ruteo determinista de evidencia web hacia módulos (primera coincidencia por regla; puede haber varias)
REGLAS_RUTEO = [
    ("NEXARYON", "benchmark de oferta y competencia", r"consultor[ií]a|consultora|agencia|despacho|proveedor|competidor|servicio[s]? de|precio|tarifa|costo|paquete|cotizaci"),
    ("NEXARYON-CI", "intención de búsqueda y contenido", r"c[oó]mo |por qu[eé]|qu[eé] es|gu[ií]a|pasos|errores|consejos|seo|posicionamiento|contenido|blog|b[uú]squeda"),
    ("ELYTHERION", "capacidades y condiciones de decisión", r"capacidad|certificaci|madurez|estructura|procesos|estandariz|profesionaliz|crecimiento"),
    ("TESSARYON", "transición industrial", r"industria|manufactura|cadena de suministro|planta|log[ií]stica|infraestructura"),
    ("KERYTHION", "asignación de capital", r"inversi[oó]n|capital|financiamiento|cr[eé]dito|retorno|presupuesto"),
    ("PHENOMENA", "fenómeno y contexto", r"encuesta|censo|estad[ií]stica|estudio|informe|tendencia|inegi|mercado"),
]
TIPOS_FUENTE = [
    ("primaria u oficial", r"\.gob\.mx$|inegi\.org\.mx$|\.gov$|banxico|worldbank|oecd|cepal"),
    ("académica", r"\.edu|scielo|repec|nber|jstor|unam\.mx|povertyactionlab|dialnet|redalyc|\.ac\.|ucv\.ve|minciencias|core\.ac"),
    ("enciclopedia", r"wikipedia\.org$"),
    ("red social", r"linkedin|facebook|instagram|youtube|tiktok|(^|\.)x\.com$|reddit|quora"),
    ("proveedor (contenido comercial)", r"hubspot|pipedrive|sage\.|salesforce|zendesk|wix\.|semrush|mailchimp|squarespace|doctoralia|mercadopago|asana|stripe"),
]


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def conectar():
    INDICE.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(INDICE)
    c.executescript("""
    create table if not exists archivos(ruta text primary key, mtime real, tam integer);
    create table if not exists chunks(id integer primary key, ruta text, linea integer, titulo text, modulo text,
        ambito text, tipo text, estado text, fecha text, peso real, origen text, texto text);
    create virtual table if not exists fts using fts5(texto, titulo, content='chunks', content_rowid='id',
        tokenize='unicode61 remove_diacritics 2');
    create index if not exists ix_chunks_ruta on chunks(ruta);
    """)
    return c


def rutas_de_tenants():
    """Rutas de la bóveda que cada tenant de cliente declara como suyas (config.json → rutas_ambito).
    La más larga gana. RAUVIA no declara rutas: es el ámbito por omisión."""
    reg = []
    for cfg in sorted(TENANTS.glob("*/config.json")):
        try:
            d = json.loads(cfg.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        t = d.get("tenant") or cfg.parent.name
        if t == "RAUVIA":
            continue
        reg += [(str(p).lower(), f"cliente:{t}") for p in d.get("rutas_ambito", []) if str(p).strip()]
    return sorted(reg, key=lambda x: -len(x[0]))


RUTAS_TENANTS = rutas_de_tenants()


def ambito_de(ruta):
    r = ruta.lower()
    if "isem" in r:
        return None                      # no se indexa
    for patron, amb in RUTAS_TENANTS:    # rutas declaradas por cada tenant de cliente
        if patron in r:
            return amb
    nombre = Path(ruta).name
    if "creativos espacios" in r or nombre.startswith("CE_") or "case-004" in r:
        return "cliente:CE"              # regla histórica de Creativos Espacios (anterior a los tenants)
    if "memoria/clientes" in r:
        return "cliente:sin-asignar"     # memoria de un cliente sin tenant: no la ve ningún tenant
    return "RAUVIA"


def modulo_de(ruta, titulo):
    s = (ruta + " " + titulo).upper()
    for m in MODULOS:
        if m in s:
            return m
    if "CONTENIDO/" in s or "MATRIZ EDITORIAL" in s:
        return "EDITORIAL"
    if "AETHRYON" in s:
        return "AETHRYON"
    return "GENERAL"


def peso_de(ruta, estado):
    r = ruta.lower()
    p = 1.0
    if "00_nucleo" in r or re.search(r"/0[1-6]_aethryon", r):
        p = 1.5                           # el núcleo v2 prevalece
    elif "knowledge_pack" in r:
        p = 0.6                           # referencia histórica
    elif "90_base_documental_heredada" in r:
        p = 0.7
    elif "/salidas/" in r:
        p = 0.8
    if estado and "superada" in estado:
        p *= 0.4
    return p


def partir(texto):
    """Fragmentos por encabezado, de hasta ~1400 caracteres. Devuelve (linea, titulo, texto)."""
    lineas = texto.split("\n")
    i = 0
    meta = {}
    if lineas and lineas[0].strip() == "---":
        for j in range(1, min(len(lineas), 60)):
            if lineas[j].strip() == "---":
                i = j + 1
                break
            m = re.match(r"^(estado|fecha_corte|tipo|version):\s*(.+)$", lineas[j])
            if m:
                meta[m.group(1)] = m.group(2).strip().strip('"')
    out, titulo, buf, ini = [], "", [], i + 1
    def cerrar():
        cuerpo = "\n".join(buf).strip()
        if len(cuerpo) >= 40:
            for k in range(0, len(cuerpo), 1400):
                out.append((ini, titulo, cuerpo[k:k + 1400]))
    for n in range(i, len(lineas)):
        l = lineas[n]
        if l.startswith("#"):
            cerrar()
            titulo, buf, ini = l.lstrip("# ").strip()[:120], [], n + 1
        else:
            buf.append(l)
    cerrar()
    return meta, out


def cmd_indexar(a):
    c = conectar()
    t0 = time.time()
    vistos, nuevos, saltados = set(), 0, 0
    for p in BOVEDA.rglob("*.md"):
        rel = p.relative_to(BOVEDA).as_posix()
        partes = set(p.relative_to(BOVEDA).parts)
        if partes & EXCLUIR_DIR or (rel.startswith("graphify-out/") and not rel.startswith("graphify-out/converted/")):
            continue
        amb = ambito_de(rel)
        if amb is None:
            saltados += 1
            continue
        st = p.stat()
        if st.st_size > 2_000_000:
            continue
        vistos.add(rel)
        fila = c.execute("select mtime, tam from archivos where ruta=?", (rel,)).fetchone()
        previo = c.execute("select ambito from chunks where ruta=? limit 1", (rel,)).fetchone()
        mismo_ambito = previo is None or previo[0] == amb      # un tenant nuevo puede cambiar el ámbito de una ruta
        if fila and abs(fila[0] - st.st_mtime) < 1e-6 and fila[1] == st.st_size and mismo_ambito and not a.todo:
            continue
        try:
            texto = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        borrar(c, rel)
        meta, frag = partir(texto)
        for linea, titulo, cuerpo in frag:
            cur = c.execute("insert into chunks(ruta,linea,titulo,modulo,ambito,tipo,estado,fecha,peso,origen,texto) values(?,?,?,?,?,?,?,?,?,?,?)",
                            (rel, linea, titulo or p.stem, modulo_de(rel, titulo), amb, meta.get("tipo", ""), meta.get("estado", ""),
                             meta.get("fecha_corte", ""), peso_de(rel, meta.get("estado", "")), "boveda", cuerpo))
            c.execute("insert into fts(rowid, texto, titulo) values(?,?,?)", (cur.lastrowid, cuerpo, titulo or p.stem))
        c.execute("insert or replace into archivos values(?,?,?)", (rel, st.st_mtime, st.st_size))
        nuevos += 1
    for (rel,) in c.execute("select ruta from archivos").fetchall():
        if rel not in vistos and not rel.startswith("web:"):
            borrar(c, rel)
            c.execute("delete from archivos where ruta=?", (rel,))
    c.commit()
    n = c.execute("select count(*) from chunks").fetchone()[0]
    print(f"Índice: {len(vistos)} archivos, {n} fragmentos. Actualizados: {nuevos}. Excluidos por ámbito: {saltados}. {time.time()-t0:.1f}s")


def borrar(c, rel):
    for (i, t, ti) in c.execute("select id, texto, titulo from chunks where ruta=?", (rel,)).fetchall():
        c.execute("insert into fts(fts, rowid, texto, titulo) values('delete',?,?,?)", (i, t, ti))
    c.execute("delete from chunks where ruta=?", (rel,))


def consulta_fts(texto):
    toks = [t for t in re.findall(r"[a-z0-9ñ]{3,}", norm(texto)) if t not in STOP]
    out = []
    for t in dict.fromkeys(toks):
        raiz = t[:-2] if len(t) > 6 and t.endswith("es") else t[:-1] if len(t) > 5 and t.endswith("s") else t
        out.append(f'"{raiz}"*')
    return " OR ".join(out)


def ambitos_de_tenant(tenant):
    return ["RAUVIA"] if tenant == "RAUVIA" else ["RAUVIA", f"cliente:{tenant}"]


def cmd_buscar(a):
    c = conectar()
    if a.abrir:
        f = c.execute("select ruta, linea, titulo, modulo, estado, fecha, ambito, texto from chunks where id=?", (a.abrir,)).fetchone()
        if not f:
            sys.exit("No existe ese fragmento.")
        if f[6] not in ambitos_de_tenant(a.tenant):
            sys.exit("Ese fragmento pertenece a otro ámbito.")
        print(f"[{a.abrir}] {f[3]} · {f[4] or 's/estado'} · {f[5] or 's/fecha'} · {f[0]}:{f[1]} — {f[2]}\n{f[7]}")
        registrar_consumo(a.tenant, "documental_abrir", 0, len(f[7]) // 4)
        return
    q = consulta_fts(a.texto)
    if not q:
        sys.exit("Consulta vacía.")
    amb = ambitos_de_tenant(a.tenant)
    sql = ("select c.id, c.ruta, c.linea, c.titulo, c.modulo, c.estado, c.fecha, c.origen, "
           "snippet(fts, 0, '', '', '…', 22), bm25(fts, 1.0, 3.0) * c.peso as s "
           "from fts join chunks c on c.id = fts.rowid where fts match ? and c.ambito in (%s) %s %s order by s limit ?"
           % (",".join("?" * len(amb)), "and c.modulo = ?" if a.modulo else "", "and c.origen = ?" if a.origen else ""))
    params = [q] + amb + ([a.modulo] if a.modulo else []) + ([a.origen] if a.origen else []) + [a.k * 3]
    filas = c.execute(sql, params).fetchall()
    limite, usado, por_ruta, salida = a.presupuesto * 4, 0, {}, []
    for f in filas:
        if por_ruta.get(f[1], 0) >= 2:          # diversidad: máx. 2 fragmentos por archivo
            continue
        tarjeta = f"[{f[0]}] {f[4]} · {f[5] or 's/estado'} · {f[6] or 's/fecha'} · {f[1]}:{f[2]} — {f[3]}\n    {' '.join(f[8].split())}"
        if usado + len(tarjeta) > limite or len(salida) >= a.k:
            break
        por_ruta[f[1]] = por_ruta.get(f[1], 0) + 1
        salida.append(tarjeta)
        usado += len(tarjeta)
    print("\n".join(salida) if salida else "Sin resultados en la bóveda para este ámbito.")
    print(f"— {len(salida)} tarjetas · ~{usado // 4} tokens · ámbito {', '.join(amb)}. Abrir: buscar --abrir ID")
    registrar_consumo(a.tenant, "documental", 0, usado // 4)


# ---------------------------------------------------------------- web

def canonica(url):
    u = urlparse(url.strip())
    host = u.netloc.lower().removeprefix("www.")
    q = [(k, v) for k, v in parse_qsl(u.query) if not k.lower().startswith(("utm_", "fbclid", "gclid", "ref", "locale", "mode"))]
    return urlunparse((u.scheme or "https", host, u.path.rstrip("/") or "/", "", urlencode(q), ""))


def dominio(url):
    h = urlparse(url).netloc.lower().removeprefix("www.")
    p = h.split(".")
    return ".".join(p[-3:]) if len(p) >= 3 and p[-2] in ("com", "org", "gob", "edu", "net") and len(p[-1]) == 2 else ".".join(p[-2:])


def tipo_fuente(url):
    h = urlparse(url).netloc.lower()
    for nombre, patron in TIPOS_FUENTE:
        if re.search(patron, h):
            return nombre
    return "medio o blog (sin clasificar)"


def rutear(texto):
    t = norm(texto)
    return [(m, motivo) for m, motivo, patron in REGLAS_RUTEO if re.search(norm(patron), t)] or [("PHENOMENA", "sin regla; clasificar")]


def leer_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def registrar_consumo(tenant, tipo, busquedas_web, tokens):
    p = TENANTS / tenant / "busqueda" / "metricas_recursos.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    nuevo = not p.exists()
    with p.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["fecha_hora", "tipo", "busquedas_web", "tokens_estimados", "nota"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), tipo, busquedas_web, tokens, "tokens estimados como caracteres/4; métrica verificable para FORGARYON"])


def cmd_plan(a):
    tdir = TENANTS / a.tenant
    icps = {i["id"]: i for i in json.loads((tdir / "icp_necesidades.json").read_text(encoding="utf-8"))}
    icp = icps.get(a.icp)
    if not icp:
        sys.exit(f"ICP {a.icp} no existe en el tenant.")
    intenciones = list(csv.DictReader((tdir / "intenciones.csv").open(encoding="utf-8")))
    piezas = {p["id"]: p for p in csv.DictReader((tdir / "piezas.csv").open(encoding="utf-8"))}
    propias = [i for i in intenciones if i["icp"] == a.icp and i["tipo"] != "control_entidad"]
    sin_cobertura = [i for i in propias if not i["pieza"] or piezas.get(i["pieza"], {}).get("estado_2026_11_09") != "publicado"]
    sint = [re.sub(r"[.;]$", "", s).lower() for s in icp["sintomas"][:3]]
    compra = icp["que_compra"][:2]
    pais = a.pais
    q = []
    if a.proposito == "editorial":
        q += [i["consulta"] for i in sin_cobertura]
        q += [f"{s} qué hacer" for s in sint[:2]]
    elif a.proposito == "benchmark":
        q += [i["consulta"] for i in propias if i["tipo"] == "proveedor"]
        q += [f"consultoría {icp['dolor'].lower().rstrip('.')} {pais}", f"{sint[0]} consultoría precio {pais}",
              f"{sint[1]} servicio para empresas {pais}"]
    elif a.proposito == "seguimiento":
        vistos = leer_jsonl(tdir / "evidencia" / "web.jsonl")
        q += list(dict.fromkeys(v["consulta"] for v in vistos if v.get("icp") == a.icp))
        q += [i["consulta"] for i in propias if i["pieza"]]
    else:  # analisis / decision
        q += [f"{icp['dolor'].lower().rstrip('.')} estudio {pais}", f"{sint[0]} estadística {pais}", f"{sint[1]} causas"]
    q = list(dict.fromkeys(x.strip() for x in q if x.strip()))[:a.max]
    plan = {"tenant": a.tenant, "icp": a.icp, "proposito": a.proposito, "fecha": date.today().isoformat(),
            "consultas": [{"id": f"Q{n+1:02d}", "texto": t} for n, t in enumerate(q)],
            "regla": "una búsqueda por consulta; modo estándar; registrar título, url y resumen; no abrir páginas salvo que la tarjeta lo requiera"}
    d = tdir / "busqueda" / "planes"
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"plan-{plan['fecha']}-{a.proposito}-icp{a.icp}.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Plan {a.proposito} · {a.tenant} · ICP {a.icp} · {len(q)} consultas (máx. {a.max})")
    for c_ in plan["consultas"]:
        print(f"  {c_['id']} {c_['texto']}")
    print(f"Guardado: {out.relative_to(BASE)}")


def cmd_ingestar(a):
    tdir = TENANTS / a.tenant
    ev = tdir / "evidencia" / "web.jsonl"
    ev.parent.mkdir(parents=True, exist_ok=True)
    previos = {r["url_canonica"]: r for r in leer_jsonl(ev)}
    datos = (Path(a.archivo).read_text(encoding="utf-8") if a.archivo else sys.stdin.read())
    entradas = [json.loads(l) for l in datos.splitlines() if l.strip()]
    c = conectar()
    hoy = date.today().isoformat()
    nuevos, repetidos, colas, consultas = [], 0, {}, set()
    for e in entradas:
        if not e.get("url") or not e.get("titulo"):
            continue
        consultas.add(e.get("consulta", ""))
        can = canonica(e["url"])
        if can in previos:
            repetidos += 1
            continue
        rid = "W-" + hashlib.sha1(can.encode()).hexdigest()[:8]
        texto = f"{e['titulo']}. {e.get('resumen', '')}"
        rutas = rutear(texto + " " + e.get("consulta", ""))
        reg = {"id": rid, "fecha_ingesta": hoy, "tenant": a.tenant, "icp": e.get("icp", a.icp or ""), "proposito": e.get("proposito", a.proposito or ""),
               "consulta": e.get("consulta", ""), "titulo": e["titulo"][:200], "url": e["url"], "url_canonica": can,
               "grupo_procedencia": dominio(can), "tipo_fuente": tipo_fuente(can), "resumen": e.get("resumen", "")[:600],
               "fecha_publicacion": e.get("fecha", ""), "tipo_evidencia": "R", "leida": False, "vyra": "pendiente",
               "modulos": [m for m, _ in rutas]}
        previos[can] = reg
        nuevos.append(reg)
        for m, motivo in rutas:
            colas.setdefault(m, []).append({"id": rid, "fecha": hoy, "motivo": motivo, "icp": reg["icp"], "titulo": reg["titulo"]})
        cur = c.execute("insert into chunks(ruta,linea,titulo,modulo,ambito,tipo,estado,fecha,peso,origen,texto) values(?,?,?,?,?,?,?,?,?,?,?)",
                        (f"web:{rid}", 0, reg["titulo"], rutas[0][0], "RAUVIA" if a.tenant == "RAUVIA" else f"cliente:{a.tenant}",
                         "fuente", "R sin leer", hoy, 0.7, "web", f"{texto} ({reg['grupo_procedencia']}; {reg['tipo_fuente']}) {can}"))
        c.execute("insert into fts(rowid, texto, titulo) values(?,?,?)", (cur.lastrowid, texto, reg["titulo"]))
    c.commit()
    with ev.open("a", encoding="utf-8") as f:
        for r in nuevos:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    for m, items in colas.items():
        p = tdir / "colas" / f"{m}.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
    registrar_consumo(a.tenant, "web_ingesta", len(consultas - {""}), sum(len(json.dumps(e)) for e in entradas) // 4)
    grupos = len({r["grupo_procedencia"] for r in nuevos})
    print(f"Ingesta {a.tenant}: {len(nuevos)} nuevas, {repetidos} repetidas, {grupos} grupos de procedencia (dominios).")
    print("Colas: " + ("; ".join(f"{m} +{len(v)}" for m, v in sorted(colas.items())) or "sin cambios"))
    print("Todas quedan como R, sin leer y con validación VYRA pendiente.")


def cmd_paquete(a):
    """Contexto mínimo de un ICP para que un modelo pequeño trabaje sin leer la bóveda."""
    tdir = TENANTS / a.tenant
    icp = {i["id"]: i for i in json.loads((tdir / "icp_necesidades.json").read_text(encoding="utf-8"))}.get(a.icp)
    if not icp:
        sys.exit(f"ICP {a.icp} no existe.")
    L = [f"PAQUETE · {a.tenant} · ICP {a.icp} · {a.proposito} · corte {date.today().isoformat()}",
         f"ICP: {icp['nombre_operativo']} Dolor: {icp['dolor']}",
         "Síntomas: " + " | ".join(icp["sintomas"][:4]),
         f"Compra: {', '.join(icp['que_compra'][:4])}. Mensaje que funciona: {icp['mensaje_que_funciona']}",
         "Evitar: " + " | ".join(icp["mensaje_que_no_funciona"][:2])]
    piezas = {p["id"]: p for p in csv.DictReader((tdir / "piezas.csv").open(encoding="utf-8"))}
    L.append("Intenciones (id · tipo · pieza/estado):")
    for i in csv.DictReader((tdir / "intenciones.csv").open(encoding="utf-8")):
        if i["icp"] == a.icp and i["tipo"] != "control_entidad":
            est = piezas.get(i["pieza"], {}).get("estado_2026_11_09", "sin pieza") if i["pieza"] else "sin pieza"
            L.append(f"  {i['id']} · {i['tipo']} · {est} · {i['consulta'][:110]}")
    gdirs = sorted(p for p in (tdir / "gsc").glob("*") if p.is_dir())
    if gdirs:
        cl = {norm(r["query"]): r for r in csv.DictReader((gdirs[-1] / "clasificacion_consultas.csv").open(encoding="utf-8"))}
        qs = [(r["Consultas principales"], r["Impresiones"], r["Posición"]) for r in csv.DictReader((gdirs[-1] / "busqueda_consultas.csv").open(encoding="utf-8"))
              if cl.get(norm(r["Consultas principales"]), {}).get("icp_probable") == a.icp]
        L.append(f"Search Console {gdirs[-1].name} (consulta · impresiones · posición): " + ("; ".join(f"{q[:60]} · {i} · {p}" for q, i, p in qs[:5]) or "sin consultas visibles del ICP"))
    tri = tdir / "salidas" / "triada_icp_v0.3.md"
    if tri.exists():
        for l in tri.read_text(encoding="utf-8").splitlines():
            if l.startswith(f"| ICP{a.icp} |"):
                c_ = [x.strip() for x in l.strip("|").split("|")]
                L.append(f"Tríada (sombra, autorrevisión): TEI {c_[1]} · compuertas fallidas {c_[2]} · NOX vitrina {c_[4]} · NPE {c_[5]} · E {c_[6]} · CARS {c_[7]} · TCI {c_[8]}")
                break
    ev = [r for r in leer_jsonl(tdir / "evidencia" / "web.jsonl") if r.get("icp") == a.icp]
    L.append(f"Evidencia web ({len(ev)} registros; todas R sin leer):")
    orden = {"primaria u oficial": 0, "académica": 1}
    for r in sorted(ev, key=lambda r: (not r["resumen"], orden.get(r["tipo_fuente"], 5), r["fecha_ingesta"]))[:a.k]:
        L.append(f"  {r['id']} · {r['tipo_fuente']} · {r['grupo_procedencia']} · {r['titulo'][:80]} — {r['resumen'][:140]}")
    L.append("Reglas: no prometer resultados; ejemplos reales solo autorizados; fórmulas y umbrales internos no se publican; lo no medido es unknown.")
    txt = "\n".join(L)
    print(txt)
    print(f"— ~{len(txt) // 4} tokens")
    registrar_consumo(a.tenant, "paquete", 0, len(txt) // 4)


def cmd_estado(a):
    c = conectar()
    n = c.execute("select count(*), count(distinct ruta) from chunks where origen='boveda'").fetchone()
    print(f"Índice: {n[1]} archivos, {n[0]} fragmentos de bóveda; {c.execute('select count(*) from chunks where origen=?', ('web',)).fetchone()[0]} tarjetas web.")
    for amb, k in c.execute("select ambito, count(*) from chunks group by ambito"):
        print(f"  ámbito {amb}: {k} fragmentos")
    tdir = TENANTS / a.tenant
    ev = leer_jsonl(tdir / "evidencia" / "web.jsonl")
    hoy = date.today().isoformat()
    print(f"Evidencia web {a.tenant}: {len(ev)} registros; {sum(1 for r in ev if r['fecha_ingesta'] == hoy)} ingresados hoy; "
          f"{len({r['grupo_procedencia'] for r in ev})} grupos de procedencia; leídas: {sum(1 for r in ev if r.get('leida'))}.")
    for p in sorted((tdir / "colas").glob("*.jsonl")) if (tdir / "colas").exists() else []:
        print(f"  cola {p.stem}: {len(leer_jsonl(p))}")
    m = tdir / "busqueda" / "metricas_recursos.csv"
    if m.exists():
        rows = list(csv.DictReader(m.open(encoding="utf-8")))
        print(f"Consumo registrado: {sum(int(r['busquedas_web']) for r in rows)} búsquedas web; ~{sum(int(r['tokens_estimados']) for r in rows)} tokens estimados en {len(rows)} operaciones.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("indexar"); s.add_argument("--todo", action="store_true"); s.set_defaults(f=cmd_indexar)
    s = sp.add_parser("buscar"); s.add_argument("texto", nargs="?", default=""); s.add_argument("--tenant", default="RAUVIA")
    s.add_argument("--k", type=int, default=6); s.add_argument("--presupuesto", type=int, default=600); s.add_argument("--modulo")
    s.add_argument("--origen", choices=["boveda", "web"]); s.add_argument("--abrir", type=int); s.set_defaults(f=cmd_buscar)
    s = sp.add_parser("plan"); s.add_argument("--tenant", default="RAUVIA"); s.add_argument("--icp", required=True)
    s.add_argument("--proposito", choices=["editorial", "benchmark", "seguimiento", "analisis", "decision"], required=True)
    s.add_argument("--max", type=int, default=6); s.add_argument("--pais", default="México"); s.set_defaults(f=cmd_plan)
    s = sp.add_parser("ingestar"); s.add_argument("--tenant", default="RAUVIA"); s.add_argument("--archivo"); s.add_argument("--icp"); s.add_argument("--proposito"); s.set_defaults(f=cmd_ingestar)
    s = sp.add_parser("paquete"); s.add_argument("--tenant", default="RAUVIA"); s.add_argument("--icp", required=True)
    s.add_argument("--proposito", default="editorial"); s.add_argument("--k", type=int, default=6); s.set_defaults(f=cmd_paquete)
    s = sp.add_parser("estado"); s.add_argument("--tenant", default="RAUVIA"); s.set_defaults(f=cmd_estado)
    a = ap.parse_args()
    if not (TENANTS / getattr(a, "tenant", "RAUVIA")).is_dir():
        sys.exit("No existe el tenant.")
    a.f(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
