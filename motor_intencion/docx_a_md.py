#!/usr/bin/env python3
"""docx_a_md.py — convierte .docx a Markdown de Obsidian sin dependencias externas.

Uso:
  docx_a_md.py convertir ORIGEN.docx DESTINO.md [--fecha AAAA-MM-DD]
  docx_a_md.py verificar ORIGEN.docx DESTINO.md      (cobertura de texto, tablas y fórmulas)

Qué conserva: títulos, párrafos, listas, tablas, negritas/cursivas, sub/superíndices, enlaces y saltos.
Qué NO conserva: imágenes (deja un marcador), cuadros de texto flotantes con formato, comentarios,
control de cambios, encabezados/pies de página, notas al pie. El .docx original no se modifica ni se borra.
Las fórmulas de estos documentos están como texto; se conservan literalmente (se escapan *, _ y $).
"""
import hashlib
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"w": W, "r": R}


def q(tag):
    return "{%s}%s" % (W, tag)


def _val(el, attr="val"):
    return el.get(q(attr)) if el is not None else None


class Doc:
    def __init__(self, path):
        self.z = zipfile.ZipFile(path)
        self.body = ET.fromstring(self.z.read("word/document.xml")).find(q("body"))
        self.styles = self._estilos()
        self.numeracion = self._numeracion()
        self.enlaces = self._enlaces()
        self.imagenes = 0
        self.imagenes_reales = 0
        self.mapa_img = {}
        self.media_dir = None
        self.prefijo = "img"
        self.avisos = set()
        for n in self.z.namelist():
            if n in ("word/footnotes.xml", "word/endnotes.xml"):
                x = self.z.read(n).decode("utf8", "ignore")
                if re.search(r"<w:t[ >]", x) and len(re.findall(r"<w:footnote ", x)) > 2:
                    self.avisos.add("tiene notas al pie o finales (no se convirtieron)")
            if n == "word/comments.xml":
                self.avisos.add("tiene comentarios (no se convirtieron)")
        dx = self.z.read("word/document.xml").decode("utf8", "ignore")
        if "<w:ins " in dx or "<w:del " in dx:
            self.avisos.add("tiene control de cambios")
        if "<w:txbxContent" in dx:
            self.avisos.add("tiene cuadros de texto flotantes")

    def _estilos(self):
        out = {}
        if "word/styles.xml" in self.z.namelist():
            for s in ET.fromstring(self.z.read("word/styles.xml")).findall(q("style")):
                nm = s.find(q("name"))
                out[s.get(q("styleId"))] = (_val(nm) or "").lower()
        return out

    def _numeracion(self):
        out = {}
        if "word/numbering.xml" not in self.z.namelist():
            return out
        root = ET.fromstring(self.z.read("word/numbering.xml"))
        absf = {}
        for a in root.findall(q("abstractNum")):
            lv = {}
            for l in a.findall(q("lvl")):
                lv[int(l.get(q("ilvl")))] = _val(l.find(q("numFmt")))
            absf[a.get(q("abstractNumId"))] = lv
        for n in root.findall(q("num")):
            aid = _val(n.find(q("abstractNumId")))
            out[n.get(q("numId"))] = absf.get(aid, {})
        return out

    def _enlaces(self):
        out = {}
        if "word/_rels/document.xml.rels" in self.z.namelist():
            for r in ET.fromstring(self.z.read("word/_rels/document.xml.rels")):
                out[r.get("Id")] = r.get("Target")
        return out


def esc(t, tabla=False):
    t = t.replace("\\", "\\\\")
    t = re.sub(r"([*`$])", r"\\\1", t)
    t = re.sub(r"(?<![A-Za-z0-9])_|_(?![A-Za-z0-9])", r"\\_", t)  # _ dentro de una palabra no abre cursiva
    if tabla:
        t = t.replace("|", "\\|")
    t = re.sub(r"<(?=[A-Za-z/!])", "&lt;", t)
    t = t.replace("[[", "\\[\\[")
    return t


def runs_a_md(doc, p, tabla=False):
    """Devuelve el texto Markdown de un párrafo (o celda) con formato mínimo."""
    piezas = []  # (texto, b, i, s, sup/sub)

    def visita(el, enlace=None):
        for ch in el:
            tag = ch.tag
            if tag == q("hyperlink"):
                visita(ch, doc.enlaces.get(ch.get("{%s}id" % R)))
            elif tag == q("r"):
                rpr = ch.find(q("rPr"))
                b = rpr is not None and rpr.find(q("b")) is not None and _val(rpr.find(q("b"))) not in ("0", "false")
                i = rpr is not None and rpr.find(q("i")) is not None and _val(rpr.find(q("i"))) not in ("0", "false")
                s = rpr is not None and rpr.find(q("strike")) is not None
                va = _val(rpr.find(q("vertAlign"))) if rpr is not None and rpr.find(q("vertAlign")) is not None else None
                for sub in ch:
                    if sub.tag == q("t"):
                        piezas.append((sub.text or "", b, i, s, va, enlace))
                    elif sub.tag == q("tab"):
                        piezas.append(("    ", False, False, False, None, None))
                    elif sub.tag in (q("br"), q("cr")):
                        piezas.append(("\n", False, False, False, None, None))
                    elif sub.tag == q("noBreakHyphen"):
                        piezas.append(("-", b, i, s, va, enlace))
                    elif sub.tag in (q("drawing"), q("pict")):
                        blip = sub.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")
                        rid = blip.get("{%s}embed" % R) if blip is not None else None
                        destino_img = doc.enlaces.get(rid) if rid else None
                        if destino_img and doc.media_dir and ("word/" + destino_img) in doc.z.namelist():
                            doc.imagenes_reales += 1
                            nombre_img = "%s_img%02d%s" % (doc.prefijo, doc.imagenes_reales, os.path.splitext(destino_img)[1].lower())
                            os.makedirs(doc.media_dir, exist_ok=True)
                            with open(os.path.join(doc.media_dir, nombre_img), "wb") as fimg:
                                fimg.write(doc.z.read("word/" + destino_img))
                            doc.mapa_img[doc.imagenes_reales] = nombre_img
                            piezas.append(("\x00IMG%d\x00" % doc.imagenes_reales, False, False, False, None, None))
                        else:
                            doc.imagenes += 1
                            piezas.append(("[forma o imagen %d omitida]" % doc.imagenes, False, False, False, None, None))
            elif tag in (q("ins"), q("smartTag"), q("sdt"), q("sdtContent"), q("fldSimple")):
                visita(ch, enlace)

    visita(p)
    # fusionar piezas contiguas con el mismo formato
    fus = []
    for t, b, i, s, va, en in piezas:
        if fus and fus[-1][1:] == (b, i, s, va, en) and t != "\n" and fus[-1][0] != "\n":
            fus[-1] = (fus[-1][0] + t,) + fus[-1][1:]
        else:
            fus.append((t, b, i, s, va, en))
    out = []
    for t, b, i, s, va, en in fus:
        if t == "\n":
            out.append("<br>")
            continue
        if t.strip() == "":
            out.append(t)
            continue
        lead = t[:len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        core = esc(t.strip(), tabla)
        if va == "subscript":
            core = "<sub>%s</sub>" % core
        elif va == "superscript":
            core = "<sup>%s</sup>" % core
        if s:
            core = "~~%s~~" % core
        if i:
            core = "*%s*" % core
        if b:
            core = "**%s**" % core
        if en and not en.startswith("#"):
            core = "[%s](%s)" % (core, en)
        out.append(lead + core + trail)
    texto = "".join(out)
    texto = re.sub(r"\*\*\s*\*\*", "", texto)
    texto = re.sub(r"\x00IMG(\d+)\x00", lambda m: "![[%s]]" % doc.mapa_img[int(m.group(1))], texto)
    return texto.strip()


def nivel_titulo(doc, p):
    ppr = p.find(q("pPr"))
    if ppr is None:
        return 0
    st = _val(ppr.find(q("pStyle")))
    nombre = doc.styles.get(st, st or "").lower() if st else ""
    m = re.match(r"(heading|t[ií]tulo)\s*(\d)", nombre) or re.match(r"(heading|ttulo)(\d)$", (st or "").lower())
    if m:
        return min(int(m.group(2)), 6)
    if nombre in ("title", "título", "titulo"):
        return 1
    if nombre in ("subtitle", "subtítulo", "subtitulo"):
        return 2
    return 0


def lista_info(doc, p):
    ppr = p.find(q("pPr"))
    if ppr is None:
        return None
    npr = ppr.find(q("numPr"))
    if npr is None:
        return None
    nid = _val(npr.find(q("numId")))
    lvl = int(_val(npr.find(q("ilvl"))) or 0)
    if nid in (None, "0"):
        return None
    fmt = doc.numeracion.get(nid, {}).get(lvl, "bullet")
    return lvl, fmt != "bullet"


def tabla_a_md(doc, tbl):
    filas = []
    for tr in tbl.findall(q("tr")):
        celdas = []
        for tc in tr.findall(q("tc")):
            tcpr = tc.find(q("tcPr"))
            span = 1
            if tcpr is not None and tcpr.find(q("gridSpan")) is not None:
                span = int(_val(tcpr.find(q("gridSpan"))) or 1)
            partes = []
            for ch in tc:
                if ch.tag == q("p"):
                    t = runs_a_md(doc, ch, True)
                    if t:
                        partes.append(t)
                elif ch.tag == q("tbl"):
                    partes.append(" / ".join(" ".join(r) for r in _plano(doc, ch)))
            celda = "<br>".join(partes).replace("\n", "<br>")
            celdas.append(celda)
            celdas += [""] * (span - 1)
        filas.append(celdas)
    if not filas:
        return ""
    n = max(len(f) for f in filas)
    filas = [f + [""] * (n - len(f)) for f in filas]
    out = ["| " + " | ".join(filas[0]) + " |", "|" + "|".join(["---"] * n) + "|"]
    for f in filas[1:]:
        out.append("| " + " | ".join(f) + " |")
    return "\n".join(out)


def _plano(doc, tbl):
    return [[" ".join(runs_a_md(doc, p) for p in tc.findall(q("p"))) for tc in tr.findall(q("tc"))]
            for tr in tbl.findall(q("tr"))]


def cuerpo_md(doc):
    bloques = []
    ult_lista = False
    contadores = {}
    for ch in doc.body:
        if ch.tag == q("p"):
            t = runs_a_md(doc, ch)
            if not t:
                if ult_lista:
                    ult_lista = False
                    contadores = {}
                continue
            h = nivel_titulo(doc, ch)
            li = lista_info(doc, ch)
            if h:
                bloques.append("\n%s %s\n" % ("#" * h, re.sub(r"^\*\*(.*)\*\*$", r"\1", t)))
                ult_lista, contadores = False, {}
            elif li:
                lvl, ordenada = li
                if ordenada:
                    contadores[lvl] = contadores.get(lvl, 0) + 1
                    for k in [k for k in contadores if k > lvl]:
                        del contadores[k]
                    marca = "%d." % contadores[lvl]
                else:
                    marca = "-"
                bloques.append("%s%s %s" % ("    " * lvl, marca, t))
                ult_lista = True
            else:
                if re.match(r"^(#|>|-\s|\+\s|\d+\.\s)", t):
                    t = "\\" + t
                bloques.append("\n" + t + "\n")
                ult_lista, contadores = False, {}
        elif ch.tag == q("tbl"):
            bloques.append("\n" + tabla_a_md(doc, ch) + "\n")
            ult_lista, contadores = False, {}
    md = "\n".join(bloques)
    return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"


def convertir(origen, destino, fecha):
    doc = Doc(origen)
    if any(n.startswith("word/media/") for n in doc.z.namelist()):
        base_md = os.path.splitext(destino)[0]
        doc.media_dir = base_md + "_imagenes"
        doc.prefijo = re.sub(r"[^A-Za-z0-9]+", "_", os.path.basename(base_md))[:40].strip("_")
    cuerpo = cuerpo_md(doc)
    raw = open(origen, "rb").read()
    nombre = os.path.basename(origen)
    base = os.path.splitext(nombre)[0]
    ver = re.search(r"v?(\d+\.\d+(?:\.\d+)?)", base)
    primero = next((l for l in cuerpo.splitlines() if l.startswith("# ")), "# " + base)
    fm = [
        "---",
        "tipo: anexo",
        "estado: sin-clasificar",
        "version: %s" % (ver.group(1) if ver else ""),
        "fecha_corte: ",
        "fecha_importacion: %s" % fecha,
        "fuente_url: ",
        "procedencia: iCloud",
        'origen_docx: "%s"' % nombre.replace('"', "'"),
        "sha256_docx: %s" % hashlib.sha256(raw).hexdigest(),
        "conversion: automatica (docx_a_md.py); revisar tablas y fórmulas contra el .docx",
        "relacionado: []",
        "tags: [conversion/docx]",
        "---",
        "",
    ]
    aviso = ["> **Conversión automática** de `%s`. El `.docx` es el original y no se modificó. Imágenes extraídas: %d. Formas o iconos omitidos: %d." % (nombre, doc.imagenes_reales, doc.imagenes)]
    for a in sorted(doc.avisos):
        aviso.append("> Aviso: %s." % a)
    aviso.append("")
    if not primero.startswith("# "):
        primero = "# " + base
    texto = "\n".join(fm + aviso) + "\n" + cuerpo
    os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(texto)
    return doc.imagenes + doc.imagenes_reales


def _palabras_docx(origen):
    z = zipfile.ZipFile(origen)
    root = ET.fromstring(z.read("word/document.xml"))
    texto = " ".join("".join(t.text or "" for t in p.iter(q("t"))) for p in root.iter(q("p")))
    return texto


def _tokens(s):
    s = re.sub(r"<br>|&lt;|\\([\\*_`$|\[\]])", lambda m: " " if m.group(0) in ("<br>",) else ("<" if m.group(0) == "&lt;" else m.group(1)), s)
    s = re.sub(r"</?(sub|sup)>", "", s)
    s = s.replace("*", "").replace("~~", "")
    return re.findall(r"[\w%$€£.,/=+\-×÷≥≤<>≈·^()]+", s.lower())


def verificar(origen, destino):
    from collections import Counter
    src = Counter(re.findall(r"\w+", _palabras_docx(origen).lower()))
    md = open(destino, encoding="utf-8").read()
    md = md.split("\n---\n", 1)[-1] if md.startswith("---") else md
    md = re.sub(r"^> .*$", "", md, flags=re.M)
    md = re.sub(r"\[forma o imagen \d+ omitida\]|!\[\[[^\]]*\]\]", "", md)
    md = re.sub(r"\\([\\*_`$|\[\]])", r"\1", md)
    md = re.sub(r"\]\([^)]*\)", "]", md)  # url de enlaces
    md = md.replace("<br>", " ")
    dst = Counter(re.findall(r"\w+", md.lower()))
    total = sum(src.values()) or 1
    faltan = sum((src - dst).values())
    sobran = sum((dst - src).values())
    filas_src = _palabras_docx(origen).count("=")
    cobertura = 1 - faltan / total
    return {"palabras_docx": total, "faltan": faltan, "sobran": sobran,
            "cobertura": round(cobertura, 4), "signos_igual_docx": filas_src, "signos_igual_md": md.count("=")}


def main(a):
    if len(a) < 4 or a[1] not in ("convertir", "verificar"):
        print(__doc__)
        return 1
    if a[1] == "convertir":
        fecha = a[a.index("--fecha") + 1] if "--fecha" in a else ""
        n = convertir(a[2], a[3], fecha)
        print("ok %s (imágenes omitidas: %d)" % (a[3], n))
    else:
        print(verificar(a[2], a[3]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
