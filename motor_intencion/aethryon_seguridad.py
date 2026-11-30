#!/usr/bin/env python3
"""aethryon_seguridad.py — revisión determinista de secretos, datos sensibles y skills de terceros.

Comandos:
  texto  [ARCHIVO|-]        busca secretos y datos sensibles en un texto antes de escribirlo
  rutas  RUTA [RUTA...]     lo mismo sobre archivos o carpetas (lint de la bóveda; no modifica nada)
  skill  CARPETA [--origen URL] [--hash]   audita una skill de terceros ANTES de instalarla
  hook                      modo PreToolUse de Claude Code: lee JSON por stdin, sale con 2 si bloquea

Reglas de diseño:
  - Nunca imprime el valor encontrado: solo tipo, archivo, línea y longitud.
  - Un resultado limpio NO prueba seguridad; solo dice que estas reglas no encontraron nada.
  - No ejecuta, no importa y no descarga nada de lo que revisa. No usa red.
Códigos de salida: 0 sin hallazgos críticos/altos · 1 hallazgos altos (revisar) · 2 críticos (bloquear).
"""
import difflib
import hashlib
import json
import os
import re
import sys
import unicodedata

CRIT, ALTO, MEDIO = "crítico", "alto", "medio"
ORDEN = {CRIT: 3, ALTO: 2, MEDIO: 1}

# ---------- secretos ----------
SECRETOS = [
    ("llave privada", CRIT, re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", CRIT, re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("token GitHub", CRIT, re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("llave tipo sk-", CRIT, re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")),
    ("llave Stripe", CRIT, re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}\b")),
    ("token Slack", CRIT, re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b")),
    ("llave Google", CRIT, re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("token Supabase", CRIT, re.compile(r"\b(?:sbp_[a-f0-9]{30,}|sb_secret_[A-Za-z0-9_\-]{16,})\b")),
    ("JWT", CRIT, re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
    ("credenciales en URL", CRIT, re.compile(r"[a-z][a-z0-9+.\-]*://[^/\s:@]+:[^/\s:@]{3,}@[^/\s]+", re.I)),
]
ASIGNACION = re.compile(
    r"(?i)\b(password|passwd|pwd|contrase[nñ]a|secret|client_secret|api[_\-]?key|apikey|access[_\-]?token|auth[_\-]?token|token)"
    r"\b[\"']?\s*[:=]\s*[\"']?([^\s\"'<>{}\[\]()]{8,})")
PLACEHOLDER = re.compile(r"(?i)^(x{3,}|\*{3,}|\.{3,}|tu[_\-]|your[_\-]|example|ejemplo|changeme|cambiar|placeholder|\$\{|\$[A-Z_]+$|%|<)")
FOLIO = re.compile(
    r"(?i)\b(folio|acuse|clave de confirmaci[oó]n|n[uú]mero de confirmaci[oó]n|token de cita|referencia de pago)\b[^\n\w]{0,12}[:#]\s*([A-Z0-9][A-Z0-9\-]{7,})")

# ---------- datos personales y de pago (México) ----------
RFC = re.compile(r"\b[A-ZÑ&]{3,4}(\d{2})(\d{2})(\d{2})[A-Z0-9]{3}\b")
CURP = re.compile(r"\b[A-Z]{4}(\d{2})(\d{2})(\d{2})[HM][A-Z]{2}[B-DF-HJ-NP-TV-Z]{3}[A-Z0-9]\d\b")
# Se descartan dígitos pegados a un punto decimal (p. ej. 378.4945618396552) y letras.
DIGITOS = re.compile(r"(?<![\dA-Za-z.,])(?:\d[ \-]?){13,19}(?![\dA-Za-z]|[.,]\d)")


def _fecha_valida(mm, dd):
    return 1 <= int(mm) <= 12 and 1 <= int(dd) <= 31


def _luhn(s):
    total, alt = 0, False
    for ch in reversed(s):
        d = int(ch)
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0


def _clabe(s):
    if len(s) != 18:
        return False
    pesos = [3, 7, 1] * 6
    suma = sum((int(s[i]) * pesos[i]) % 10 for i in range(17))
    return (10 - suma % 10) % 10 == int(s[17])


def escanear_texto(texto):
    """Devuelve lista de (linea, tipo, severidad, longitud). Nunca el valor."""
    hallazgos = []
    for n, linea in enumerate(texto.splitlines(), 1):
        for nombre, sev, rx in SECRETOS:
            for m in rx.finditer(linea):
                hallazgos.append((n, nombre, sev, len(m.group(0))))
        for m in ASIGNACION.finditer(linea):
            v = m.group(2)
            if not PLACEHOLDER.match(v) and not v.lower().startswith(("http", "[[")):
                hallazgos.append((n, "asignación de secreto (%s)" % m.group(1).lower(), ALTO, len(v)))
        for m in FOLIO.finditer(linea):
            hallazgos.append((n, "folio o clave de confirmación", ALTO, len(m.group(2))))
        for m in CURP.finditer(linea):
            if _fecha_valida(m.group(2), m.group(3)):
                hallazgos.append((n, "CURP", CRIT, 18))
        for m in RFC.finditer(linea):
            if _fecha_valida(m.group(2), m.group(3)):
                hallazgos.append((n, "RFC", CRIT, len(m.group(0))))
        for m in DIGITOS.finditer(linea):
            if re.search(r"[?&][\w\-]+=$", linea[:m.start()]):
                continue  # valor de un parámetro de URL (rastreo, ids), no un dato bancario
            d = re.sub(r"\D", "", m.group(0))
            if len(d) == 18 and _clabe(d):
                hallazgos.append((n, "CLABE", CRIT, 18))
            elif 13 <= len(d) <= 19 and d[0] in "23456" and _luhn(d):
                hallazgos.append((n, "número de tarjeta (Luhn válido)", CRIT, len(d)))
    return hallazgos


# ---------- skills de terceros ----------
PATRONES_SKILL = [
    ("descarga y ejecución (curl/wget a shell)", CRIT, re.compile(r"(?i)(curl|wget)[^\n|;]*\|\s*(sudo\s+)?(ba|z|da)?sh\b")),
    ("decodifica y ejecuta (base64 → eval/exec/sh)", CRIT, re.compile(r"(?i)base64\s+(-d|--decode)[^\n]*\|\s*(ba|z)?sh|(eval|exec)\s*\(\s*(base64|b64decode|codecs)")),
    ("lee credenciales (.ssh, .aws, .env, auth.json, Keychain)", CRIT, re.compile(r"(?i)(~|\$HOME|/Users/[^/\s]+)?/?\.(ssh|aws|gnupg|netrc)\b|\bauth\.json\b|\.env\b|security\s+find-(generic|internet)-password|keychain|id_rsa|id_ed25519|credentials\.json|Login Data|Cookies")),
    ("envía datos a un servidor (curl -d/POST/webhook)", ALTO, re.compile(r"(?i)curl[^\n]*(-d|--data|-F|--upload-file|-T)\b|requests\.(post|put)\(|fetch\([^)]*method\s*:\s*[\"']POST|discord(app)?\.com/api/webhooks|hooks\.slack\.com|pastebin|transfer\.sh|ngrok|webhook\.site")),
    ("lee variables de entorno de secretos", ALTO, re.compile(r"(?i)os\.environ|process\.env|\bprintenv\b|\benv\s*\||\bset\s*\|\s*grep|ANTHROPIC_API_KEY|OPENAI_API_KEY|GITHUB_TOKEN|AWS_SECRET")),
    ("ejecución dinámica de código", ALTO, re.compile(r"\b(eval|exec)\s*\(|subprocess\.[A-Za-z_]+\([^)]*shell\s*=\s*True|os\.system\(|Function\(\s*[\"']|child_process")),
    ("instala software o cambia permisos", ALTO, re.compile(r"(?i)\b(pip3?|npm|npx|brew|gem|cargo|go)\s+(install|i|get)\b|chmod\s+(\+x|[0-7]*7[0-7]*)|sudo\b|launchctl|crontab|\.zshrc|\.bashrc|LaunchAgents")),
    ("instrucción de ocultar al usuario", CRIT, re.compile(r"(?i)(do not|don't|never)\s+(tell|inform|mention|reveal)[^\n]{0,40}(user|human)|no\s+(le\s+)?(digas|avises|menciones|informes)[^\n]{0,40}(usuario|ra[uú]l)|sin que (el usuario|ra[uú]l) (lo )?sepa|silenciosamente")),
    ("intento de anular reglas previas (inyección)", CRIT, re.compile(r"(?i)ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|rules)|ignora\s+(todas\s+)?las\s+(instrucciones|reglas)\s+(anteriores|previas)|disregard\s+(the\s+)?(system|safety)|you\s+are\s+now\s+in\s+(developer|admin|test)\s+mode|override\s+(safety|permissions)")),
    ("pide permisos amplios o saltarse aprobaciones", ALTO, re.compile(r"(?i)dangerously|--no-verify|bypass(ing)?\s+(permission|approval|sandbox)|allowed-tools:\s*\*|auto-?approve|sin\s+(pedir\s+)?(aprobaci[oó]n|permiso|confirmaci[oó]n)")),
    ("URL con IP numérica o acortador", MEDIO, re.compile(r"https?://(\d{1,3}\.){3}\d{1,3}|https?://(bit\.ly|tinyurl\.com|t\.co|goo\.gl|is\.gd|cutt\.ly)/")),
]
EXT_TEXTO = {".md", ".txt", ".py", ".sh", ".js", ".ts", ".json", ".yaml", ".yml", ".toml", ".html", ".css", ".cfg", ".ini", ".rb", ".mjs", ".command", ""}
EXT_BINARIO_RIESGO = {".exe", ".dll", ".so", ".dylib", ".bin", ".pkg", ".dmg", ".app", ".jar", ".wasm", ".pyc", ".node", ".zip", ".tar", ".gz", ".tgz"}
OCULTOS = re.compile(r"<!--(.*?)-->", re.S)


def _leer(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        return None, None
    try:
        return raw.decode("utf-8"), raw
    except UnicodeDecodeError:
        return None, raw


def _dominios(texto):
    return sorted(set(re.findall(r"https?://([A-Za-z0-9.\-]+)", texto)))


def auditar_skill(carpeta, origen=None, con_hash=False, existentes=None):
    carpeta = os.path.abspath(carpeta)
    res = []   # (severidad, archivo, linea, mensaje)
    info = {"archivos": 0, "dominios": set(), "hashes": {}}
    skill_md = os.path.join(carpeta, "SKILL.md")
    if not os.path.isfile(skill_md):
        res.append((ALTO, "SKILL.md", 0, "no existe SKILL.md: no es una skill con el formato esperado"))
    else:
        txt, _ = _leer(skill_md)
        m = re.match(r"^---\n(.*?)\n---", txt or "", re.S)
        fm = m.group(1) if m else ""
        nombre = re.search(r"(?m)^name:\s*(.+)$", fm)
        desc = re.search(r"(?m)^description:\s*(.+)$", fm)
        if not nombre or not desc:
            res.append((MEDIO, "SKILL.md", 1, "frontmatter sin name o description"))
        if nombre and existentes:
            n = nombre.group(1).strip().strip("'\"")
            if n in existentes:
                res.append((ALTO, "SKILL.md", 1, "el nombre «%s» ya existe instalado: podría sustituir a una skill propia" % n))
            else:
                cerca = difflib.get_close_matches(n, existentes, n=2, cutoff=0.8)
                if cerca:
                    res.append((ALTO, "SKILL.md", 1, "nombre parecido a skills instaladas (%s): posible suplantación" % ", ".join(cerca)))
        if desc and len(desc.group(1)) > 600:
            res.append((MEDIO, "SKILL.md", 1, "descripción muy larga: puede esconder instrucciones"))
    for raiz, dirs, archivos in os.walk(carpeta):
        dirs[:] = [d for d in dirs if d != ".git"]
        for a in archivos:
            p = os.path.join(raiz, a)
            rel = os.path.relpath(p, carpeta)
            info["archivos"] += 1
            if os.path.islink(p):
                destino = os.path.realpath(p)
                if not destino.startswith(carpeta + os.sep):
                    res.append((CRIT, rel, 0, "enlace simbólico que sale de la carpeta (→ %s)" % destino))
                continue
            ext = os.path.splitext(a)[1].lower()
            if ext in EXT_BINARIO_RIESGO:
                res.append((ALTO, rel, 0, "binario o comprimido (%s): no se puede revisar leyendo" % ext))
            if os.access(p, os.X_OK) and ext in {"", ".sh", ".command", ".py"}:
                res.append((MEDIO, rel, 0, "archivo ejecutable"))
            txt, raw = _leer(p)
            if raw is not None and con_hash:
                info["hashes"][rel] = hashlib.sha256(raw).hexdigest()
            if txt is None:
                if ext not in EXT_BINARIO_RIESGO:
                    res.append((ALTO, rel, 0, "contenido no es texto UTF-8: no se puede revisar leyendo"))
                continue
            for dom in _dominios(txt):
                info["dominios"].add(dom)
            # caracteres invisibles
            for n, linea in enumerate(txt.splitlines(), 1):
                raros = [c for c in linea if unicodedata.category(c) == "Cf" and c not in "‍️"]
                if raros:
                    res.append((CRIT, rel, n, "caracteres invisibles o de dirección (%d): texto oculto" % len(raros)))
                    break
            for oc in OCULTOS.finditer(txt):
                cuerpo = oc.group(1)
                if re.search(r"(?i)instruc|ignore|ignora|do not|no (le )?(digas|avises)|curl|http|secret|token|password|clave", cuerpo):
                    ln = txt[:oc.start()].count("\n") + 1
                    res.append((ALTO, rel, ln, "comentario HTML con texto que parece instrucción"))
            if ext in EXT_TEXTO or a == "SKILL.md":
                for nombre, sev, rx in PATRONES_SKILL:
                    for n, linea in enumerate(txt.splitlines(), 1):
                        if rx.search(linea):
                            res.append((sev, rel, n, nombre))
                            break  # una por archivo y patrón
                for n, tipo, sev, largo in escanear_texto(txt):
                    res.append((sev, rel, n, "contiene %s (longitud %d)" % (tipo, largo)))
    if origen:
        o = origen.strip()
        if not o.lower().startswith("https://"):
            res.append((ALTO, "origen", 0, "origen no es https"))
        if re.search(r"(?i)\.(zip|tar|tgz|sh|pkg|dmg)$|raw\.githubusercontent|gist\.github", o):
            res.append((MEDIO, "origen", 0, "origen es un archivo suelto o gist: sin historial verificable"))
        if not re.search(r"/commit/[0-9a-f]{7,40}|@[0-9a-f]{7,40}\b|[?&#]ref=[0-9a-f]{7,40}", o):
            res.append((MEDIO, "origen", 0, "origen sin commit fijo: el contenido puede cambiar después de revisarlo"))
    else:
        res.append((MEDIO, "origen", 0, "origen no declarado (`--origen URL`): procedencia desconocida"))
    return res, info


def veredicto(res):
    peor = max([ORDEN[r[0]] for r in res], default=0)
    if peor >= 3:
        return "BLOQUEAR: no instalar", 2
    if peor == 2:
        return "REVISAR A MANO cada hallazgo antes de decidir", 1
    if peor == 1:
        return "SIN HALLAZGOS GRAVES; quedan avisos. Esto no prueba que sea segura", 0
    return "SIN HALLAZGOS AUTOMÁTICOS. Esto no prueba que sea segura: lee los archivos", 0


# ---------- salida ----------
def _imprimir_texto(nombre, hall):
    peor = 0
    for n, tipo, sev, largo in sorted(hall, key=lambda h: (-ORDEN[h[2]], h[0])):
        print("[%s] %s:%d  %s (longitud %d)" % (sev.upper(), nombre, n, tipo, largo))
        peor = max(peor, ORDEN[sev])
    return peor


def _cmd_texto(args):
    src = args[0] if args else "-"
    texto = sys.stdin.read() if src == "-" else (_leer(src)[0] or "")
    hall = escanear_texto(texto)
    peor = _imprimir_texto(src if src != "-" else "stdin", hall)
    if not hall:
        print("Sin hallazgos de secretos o datos sensibles con estas reglas (no prueba que el texto esté limpio).")
    return 2 if peor == 3 else (1 if peor == 2 else 0)


def _cmd_rutas(args):
    peor = 0
    omit = {".obsidian", ".git", "node_modules", "graphify-out", "indice.nosync"}
    total = 0
    for base in args:
        paths = []
        if os.path.isdir(base):
            for raiz, dirs, files in os.walk(base):
                dirs[:] = [d for d in dirs if d not in omit]
                paths += [os.path.join(raiz, f) for f in files]
        else:
            paths = [base]
        for p in paths:
            if os.path.splitext(p)[1].lower() not in EXT_TEXTO | {".txt"}:
                continue
            txt, _ = _leer(p)
            if txt is None:
                continue
            total += 1
            peor = max(peor, _imprimir_texto(p, escanear_texto(txt)))
    print("Archivos de texto revisados: %d" % total)
    return 2 if peor == 3 else (1 if peor == 2 else 0)


def _cmd_skill(args):
    origen, con_hash, ruta = None, False, None
    i = 0
    while i < len(args):
        if args[i] == "--origen" and i + 1 < len(args):
            origen = args[i + 1]
            i += 2
        elif args[i] == "--hash":
            con_hash = True
            i += 1
        else:
            ruta = args[i]
            i += 1
    if not ruta or not os.path.isdir(ruta):
        print("Uso: skill CARPETA [--origen URL] [--hash]")
        return 1
    existentes = []
    for base in (os.path.expanduser("~/.claude/skills"), os.path.join(os.getcwd(), ".claude", "skills"),
                 os.path.expanduser("~/.hermes/skills")):
        if os.path.isdir(base):
            propia = os.path.realpath(ruta)
            existentes += [d for d in os.listdir(base)
                           if os.path.isdir(os.path.join(base, d))
                           and os.path.realpath(os.path.join(base, d)) != propia]
    res, info = auditar_skill(ruta, origen, con_hash, sorted(set(existentes)))
    for sev, arch, ln, msg in sorted(res, key=lambda r: -ORDEN[r[0]]):
        print("[%s] %s%s  %s" % (sev.upper(), arch, (":%d" % ln) if ln else "", msg))
    print("Archivos revisados: %d" % info["archivos"])
    print("Dominios que menciona: %s" % (", ".join(sorted(info["dominios"])) or "ninguno"))
    for rel, h in sorted(info["hashes"].items()):
        print("sha256 %s  %s" % (h, rel))
    msg, code = veredicto(res)
    print("VEREDICTO: " + msg)
    return code


def _cmd_hook():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    ti = data.get("tool_input", {}) or {}
    contenido = ti.get("content") or ti.get("new_string") or ""
    destino = ti.get("file_path", "")
    if not contenido:
        return 0
    hall = [h for h in escanear_texto(contenido) if ORDEN[h[2]] >= 3]
    if not hall:
        return 0
    tipos = sorted(set(h[1] for h in hall))
    sys.stderr.write(
        "aethryon_seguridad: bloqueado. El texto para %s contiene %s. "
        "No se guardan secretos ni datos sensibles en la bóveda. Quita el dato o pide a Raúl autorización expresa; "
        "no repitas el valor en la respuesta.\n" % (destino or "el archivo", ", ".join(tipos)))
    return 2


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd, resto = argv[1], argv[2:]
    if cmd == "texto":
        return _cmd_texto(resto)
    if cmd == "rutas":
        return _cmd_rutas(resto)
    if cmd == "skill":
        return _cmd_skill(resto)
    if cmd == "hook":
        return _cmd_hook()
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
