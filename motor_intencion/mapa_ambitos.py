"""Agrupa las notas de la bóveda por ámbito para que el grafo de Obsidian se vea ordenado.

Uso (desde cualquier carpeta, con python3 -I):
  mapa_ambitos.py contar   RAIZ          cuenta notas por grupo, sin escribir
  mapa_ambitos.py generar  RAIZ          escribe un «Mapa de ámbito — X.md» por grupo en la raíz
  mapa_ambitos.py consultas              imprime las consultas de color para la vista de grafo

Un grupo se define por fragmentos de ruta. Gana el primer grupo que coincide.
Los mismos fragmentos generan los mapas y las consultas de color, para que no se contradigan.
Solo lee notas .md. No toca .obsidian ni las notas que enlaza.
"""
import os
import sys
import unicodedata

FECHA = "2026-11-25"
PREFIJO = "Mapa de ámbito — "
OCULTAS = {".obsidian", ".claude", ".git", ".trash"}

# (nombre, color RGB, fragmentos de ruta, crear mapa)
GRUPOS = [
    ("Herramientas", 0x6B7280, ["graphify-out/", "copilot/"], False),
    ("Vyrkhael", 0xD4AF37, ["Vyrkhael/"], True),
    ("Creativos Espacios", 0xF59E0B, [
        "Creativos Espacios", "tenants/CE/", "FORGARYON/DRAFT/CE_",
        "Expedientes/2026-", "Expedientes/CE", "Viking LATAM"], True),
    ("ISEM", 0x10B981, ["ISEM"], True),
    ("RAUVIA", 0x3B82F6, [
        "RAUVIA/", "RAUVIA ONE PERSON COMPANY", "— RAUVIA", "RAUVIA —",
        "Memoria RAUVIA", "Perfil/", "ORDARYON/11_Soporte/"], True),
    ("AETHRYON", 0x8B5CF6, ["AETHRYON/", "— AETHRYON", "Interacci"], True),
    ("FORGARYON", 0xEC4899, ["FORGARYON/", "— FORGARYON"], True),
    ("ORDARYON", 0x14B8A6, ["ORDARYON/", "ORDARYON —", "— ORDARYON"], True),
]

DESCRIPCION = {
    "Vyrkhael": "ámbito personal: origen simbólico, consejo de arquetipos, consultas y flujos. No es evidencia",
    "Creativos Espacios": "cliente de RAUVIA. Su información no se reutiliza en otros clientes",
    "ISEM": "ámbito separado de RAUVIA",
    "RAUVIA": "la firma: empresa, sitio, contenido, prospección, backoffice propio y clientes del frente comercial",
    "FORGARYON": "motor de cuantificación de recursos y costos",
    "ORDARYON": "backoffice: agentes, reglas, tareas y plantillas",
    "AETHRYON": "núcleo, anexos, base heredada y notas del sistema",
}


# Puentes entre ámbitos: notas que unen dos mapas. Cada mapa las enlaza para que el grafo las una.
PUENTES = {
    "Creativos Espacios": [
        ("Creativos Espacios × FORGARYON — cotización de arquitectura", "cómo se cotiza la arquitectura de CE con FORGARYON"),
        ("Mapa de ámbito — FORGARYON", "el motor que cuantifica sus costos"),
        ("Mapa de ámbito — RAUVIA", "CE es cliente de RAUVIA"),
        ("Mapa de ámbito — ORDARYON", "bitácora y tareas de backoffice de CE"),
    ],
    "FORGARYON": [
        ("Creativos Espacios × FORGARYON — cotización de arquitectura", "cotizaciones de CE con este motor"),
        ("Mapa de ámbito — Creativos Espacios", "proyectos y cotizaciones de CE"),
        ("Mapa de ámbito — AETHRYON", "acoplamiento débil con AETHRYON (AF-INTEROP)"),
    ],
    "AETHRYON": [("Mapa de ámbito — FORGARYON", "motor de costos con acoplamiento débil")],
    "RAUVIA": [("Mapa de ámbito — Creativos Espacios", "cliente de RAUVIA"),
               ("Mapa de ámbito — ORDARYON", "backoffice propio")],
    "ORDARYON": [("Mapa de ámbito — RAUVIA", "backoffice de RAUVIA"),
                 ("Mapa de ámbito — Creativos Espacios", "bitácora de CE")],
}


def norm(s):
    return unicodedata.normalize("NFC", s).casefold()


def grupo_de(ruta):
    r = norm(ruta)
    for nombre, _color, fragmentos, _mapa in GRUPOS:
        if any(norm(f) in r for f in fragmentos):
            return nombre
    return None


def notas(raiz):
    for carpeta, subs, nombres in os.walk(raiz):
        subs[:] = sorted(s for s in subs if s not in OCULTAS and not s.startswith("."))
        for n in sorted(nombres):
            if n.endswith(".md") and not n.startswith("."):
                yield unicodedata.normalize("NFC", os.path.relpath(os.path.join(carpeta, n), raiz))


def clasificar(raiz):
    grupos = {g[0]: [] for g in GRUPOS}
    sin_grupo = []
    for ruta in notas(raiz):
        if os.path.basename(ruta).startswith(PREFIJO):
            continue
        g = grupo_de(ruta)
        (grupos[g] if g else sin_grupo).append(ruta)
    return grupos, sin_grupo


def escribir_mapa(raiz, nombre, rutas):
    por_carpeta = {}
    for r in rutas:
        por_carpeta.setdefault(os.path.dirname(r) or "(raíz)", []).append(r)
    lineas = [
        "---", "tipo: indice", "estado: borrador", "version: 0.1.0", f"fecha_corte: {FECHA}",
        "procedencia: conversación",
        'relacionado: ["[[index]]", "[[CLAUDE]]"]',
        "tags: [mapa/ambito]", "---", "",
        f"# {PREFIJO}{nombre}", "",
        f"> **Esencial:** agrupa las {len(rutas)} notas de {nombre} ({DESCRIPCION[nombre]}). "
        "Sirve para navegar y para que el grafo las dibuje juntas. "
        "Lo genera `mapa_ambitos.py`; no se edita a mano: se regenera.", "",
        "Regla del grupo: fragmentos de ruta "
        + ", ".join(f"`{f}`" for f in next(g[2] for g in GRUPOS if g[0] == nombre))
        + ". Una nota pertenece al primer grupo que coincide. Volver al [[index]].", "",
    ]
    if PUENTES.get(nombre):
        lineas.append("## Puentes con otros ámbitos")
        lineas.append("")
        for destino, motivo in PUENTES[nombre]:
            lineas.append(f"- [[{destino}]]: {motivo}")
        lineas.append("")
    for carpeta in sorted(por_carpeta):
        lineas.append(f"## {carpeta}")
        lineas.append("")
        for r in por_carpeta[carpeta]:
            destino = r[:-3]
            alias = os.path.basename(destino)
            lineas.append(f"- [[{destino}|{alias}]]")
        lineas.append("")
    ruta = os.path.join(raiz, f"{PREFIJO}{nombre}.md")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    return ruta


def consultas():
    # Cada consulta excluye los fragmentos de los grupos anteriores: así el color no depende
    # del orden en que Obsidian aplique los grupos. Los fragmentos evitan letras acentuadas
    # para no depender de cómo el sistema guarda los acentos en los nombres de archivo.
    salida = []
    previos = []
    for nombre, color, fragmentos, _mapa in GRUPOS:
        q = "(" + " OR ".join(f'path:"{f}"' for f in fragmentos) + ")"
        q += "".join(f' -path:"{f}"' for f in previos)
        previos.extend(fragmentos)
        salida.append({"query": q, "color": {"a": 1, "rgb": color}, "_grupo": nombre})
    return salida


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("contar", "generar", "consultas"):
        print(__doc__)
        return 2
    if sys.argv[1] == "consultas":
        for c in consultas():
            print(f"{c['_grupo']}: #{c['color']['rgb']:06X}  {c['query']}")
        return 0
    raiz = sys.argv[2]
    grupos, sin_grupo = clasificar(raiz)
    for nombre, _c, _f, mapa in GRUPOS:
        print(f"{len(grupos[nombre]):4d}  {nombre}{'' if mapa else '  (sin mapa)'}")
    print(f"{len(sin_grupo):4d}  sin grupo (raíz e índices generales)")
    if sys.argv[1] == "contar":
        for r in sin_grupo:
            print("      ", r)
        return 0
    for nombre, _c, _f, mapa in GRUPOS:
        if mapa and grupos[nombre]:
            print("escrito:", os.path.basename(escribir_mapa(raiz, nombre, grupos[nombre])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
