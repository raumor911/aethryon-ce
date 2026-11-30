"""Lectura del catálogo CE v01 desde el XML del XLSX, sin evaluar fórmulas.

Uso: python3 -I catalogo_ce.py CE_catalogo_cotizador_parametrico_v01.xlsx
Cada hoja contiene encabezados por coordenada, registros por encabezado y
filas_adicionales por coordenada (títulos, parámetros y notas fuera de la tabla).
Los números XML son Decimal. Las fechas XML se conservan como texto literal.
"""

import posixpath
import re
import sys
from decimal import Decimal, InvalidOperation
from zipfile import BadZipFile, ZipFile
from xml.etree import ElementTree as ET


ARCHIVO = "CE_catalogo_cotizador_parametrico_v01.xlsx"
ESQUEMA = {
    "Cotizador": (11, (
        "ID concepto", "Concepto", "Unidad", "Cantidad", "PU base sin IVA",
        "Factor actualización", "PU actualizado", "Importe sin IVA", "Estado fuente",
        "Precio confirmado", "Estado partida", "Origen",
    )),
    "Aberturas": (5, ("Entrada / cálculo", "Valor", "Criterio")),
    "Catalogo": (5, (
        "ID único", "Código fuente", "Concepto y alcance", "Unidad", "Tipo de base",
        "PU sin IVA / APU nuevo", "Estado", "Fuente", "Hoja / celda",
        "Observaciones iguales", "Notas",
    )),
    "APU": (5, (
        "ID", "Código fuente", "Concepto", "Unidad", "CD fuente", "CD recalculado",
        "Diferencia CD", "Indirectos", "Financiamiento", "Utilidad", "PU nuevo sin IVA",
        "PU fuente sin IVA", "Diferencia PU", "Estado", "Fuente", "Hoja / celda",
        "Origen revisado",
    )),
    "Recetas": (5, (
        "ID APU", "Grupo", "Código recurso", "Descripción", "Unidad",
        "Costo recurso editable", "Consumo / rendimiento", "Operación",
        "Importe recalculado", "Importe fuente", "Diferencia", "Fuente", "Celda original",
        "Fórmula original",
    )),
    "Insumos": (5, (
        "Fuente", "Hoja", "Celda", "Código", "Descripción", "Unidad / presentación",
        "Precio original", "Base / vigencia", "URL",
    )),
    "Historial": (5, (
        "Fuente", "Hoja", "Celda precio", "Código", "Descripción", "Unidad",
        "Precio original", "Cantidad", "Importe guardado", "Fórmula precio",
        "Base fiscal / moneda", "URL",
    )),
    "Hallazgos": (5, ("Tipo", "Hallazgo", "Fuente", "Hoja / celda", "Tratamiento")),
    "Formulas": (5, (
        "Fuente", "Hoja", "Celda", "Fórmula original (texto)", "Resultado guardado",
        "Dependencia",
    )),
    "Fuentes": (5, ("ID", "Archivo", "Carpeta de origen", "URL Drive", "SHA-256",
                    "Fecha de modificación Drive")),
}
REQUERIDOS = {
    "Cotizador": ("A", "B"), "Aberturas": ("A",), "Catalogo": ("A", "B", "C"),
    "APU": ("A", "B", "C"), "Recetas": ("A", "C", "D"), "Insumos": ("D", "E"),
    "Historial": ("D", "E"), "Hallazgos": ("B",), "Fuentes": ("A", "B"),
}
CLAVES = {
    "Cotizador": "A", "Aberturas": "A", "Catalogo": "A", "APU": "A",
    "Recetas": "ALM", "Insumos": "ABC", "Historial": "ABC",
    "Formulas": "ABC", "Fuentes": "A",
}
NUMERICAS = {
    "Cotizador": "DEFGH", "Aberturas": "B", "Catalogo": "FJ", "APU": "EFGHIJKLM",
    "Recetas": "FGIJK", "Insumos": "G", "Historial": "GHI", "Formulas": "E",
}
COLUMNAS_FUENTE = {
    "Catalogo": "H", "APU": "O", "Recetas": "L", "Insumos": "A", "Historial": "A",
    "Hallazgos": "C", "Formulas": "A",
}
NUMERO_XML = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?")
NUMERO_TEXTO = re.compile(r"[+-]?(?:[0-9]+(?:[.,][0-9]+)*|[.,][0-9]+)(?:[Ee][+-]?[0-9]+)?%?")
CORREO = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|mailto:|(?:wa\.me/|whatsapp\.com/send\?)", re.I)
CAMPO_PRIVADO = re.compile(
    r"\b(?:tel(?:[eé]fono)?\.?|celular|whatsapp|e-mail|correo(?: electr[oó]nico)?|"
    r"contacto|clabe(?: interbancaria)?|cuenta bancaria|tarjeta(?: de cr[eé]dito)?|"
    r"beneficiario|paciente|expediente cl[ií]nico)\s*[:=]\s*\S", re.I,
)
NUMERO_PRIVADO = re.compile(
    r"(?:\+?52[ .-]?)?\(?[0-9]{2,3}\)?[ .-][0-9]{3,4}[ .-][0-9]{4}"
    r"|[0-9]{10}|[0-9]{16,19}|(?:[0-9]{4}[ -]){3}[0-9]{4}"
)
REFERENCIA = re.compile(r"(?<![\w.])(?:'([^']+)'|([\w.]+))!\$?([A-Z]+)\$?([1-9][0-9]*)"
                       r"(?::\$?([A-Z]+)\$?([1-9][0-9]*))?")


def _hallazgo(lista, tipo, hoja, celda, mensaje):
    lista.append({"tipo": tipo, "hoja": hoja, "celda": celda, "mensaje": mensaje})


def _columna(celda):
    return celda.rstrip("0123456789")


def _texto_enriquecido(elemento):
    if elemento is None:
        return None
    trozos = [elemento.findtext("{*}t", "")]
    trozos.extend(tramo.findtext("{*}t", "") for tramo in elemento.findall("{*}r"))
    return "".join(trozos) or None


def _es_privado(texto, revisar_numero=False):
    return isinstance(texto, str) and (
        CORREO.search(texto)
        or CAMPO_PRIVADO.search(texto)
        or (revisar_numero and NUMERO_PRIVADO.fullmatch(texto.strip()))
    )


def _leer_celda(elemento, cadenas, hoja, celda, hallazgos):
    tipo = elemento.get("t", "n")
    texto = elemento.findtext("{*}v") or None
    formula = elemento.find("{*}f")
    expresion = (formula.text or None) if formula is not None else None
    try:
        if tipo == "inlineStr":
            valor = _texto_enriquecido(elemento.find("{*}is"))
        elif texto is None:
            valor = None
        elif tipo == "s":
            indice = int(texto)
            if indice < 0:
                raise ValueError
            valor = cadenas[indice]
        elif tipo == "n" and NUMERO_XML.fullmatch(texto):
            valor = Decimal(texto)
        elif tipo == "b" and texto in ("0", "1"):
            valor = texto == "1"
        elif tipo in ("str", "d", "e"):
            valor = texto
        else:
            raise ValueError
    except (ValueError, IndexError, InvalidOperation):
        valor = None
        _hallazgo(hallazgos, "celda_no_legible", hoja, celda,
                   "Valor XML no legible. Se conservó como None.")

    if _es_privado(valor, revisar_numero=tipo in ("s", "str", "inlineStr")) or _es_privado(expresion):
        _hallazgo(hallazgos, "dato_personal", hoja, celda,
                   f"dato personal encontrado en hoja {hoja}, celda {celda}, no copiado")
        return {"celda": celda, "valor": None}

    if formula is None:
        return {"celda": celda, "valor": valor}
    if expresion is None:
        _hallazgo(hallazgos, "formula_no_legible", hoja, celda,
                   "Fórmula sin texto propio en XML. Se conservó como None.")
    resultado = {"celda": celda, "formula": expresion, "valor_guardado": valor}
    if formula.attrib:
        resultado["atributos_formula"] = dict(formula.attrib)
    return resultado


def _valor(celda):
    return celda.get("valor_guardado", celda.get("valor"))


def _leer_hoja(raiz, nombre, cadenas):
    fila_encabezado = ESQUEMA.get(nombre, (5, ()))[0]
    filas = {}
    hallazgos = []
    for fila in raiz.findall("{*}sheetData/{*}row"):
        numero = int(fila.attrib["r"])
        filas[numero] = {}
        for elemento in fila.findall("{*}c"):
            celda = elemento.attrib["r"]
            filas[numero][celda] = _leer_celda(elemento, cadenas, nombre, celda, hallazgos)

    encabezados = {
        celda: _valor(dato) for celda, dato in filas.get(fila_encabezado, {}).items()
    }
    columnas = {_columna(celda): nombre for celda, nombre in encabezados.items()}
    registros = []
    adicionales = []
    for numero, celdas in filas.items():
        if numero == fila_encabezado:
            continue
        registro = {"hoja": nombre, "fila": numero}
        if numero < fila_encabezado or (nombre == "Cotizador" and numero > 31):
            adicionales.append({**registro, "celdas": celdas})
            continue
        extras = celdas.copy()
        for columna, encabezado in columnas.items():
            celda = f"{columna}{numero}"
            if isinstance(encabezado, str) and encabezado and encabezado not in registro:
                registro[encabezado] = extras.pop(celda, {"celda": celda, "valor": None})
        if extras:
            registro["celdas_sin_encabezado"] = extras
        registros.append(registro)
    return {"encabezados": encabezados, "registros": registros, "filas_adicionales": adicionales,
            "hallazgos_lectura": hallazgos}


def cargar_catalogo(ruta_xlsx):
    """Devuelve un dict ordenado como el libro, con una estructura por hoja."""
    with ZipFile(ruta_xlsx) as paquete:
        libro = ET.fromstring(paquete.read("xl/workbook.xml"))
        relaciones = ET.fromstring(paquete.read("xl/_rels/workbook.xml.rels"))
        destinos = {
            r.attrib["Id"]: posixpath.normpath(posixpath.join("xl", r.attrib["Target"])).lstrip("/")
            for r in relaciones if r.get("TargetMode") != "External"
        }
        ruta_cadenas = next((destinos[r.attrib["Id"]] for r in relaciones
                             if r.get("Type", "").endswith("/sharedStrings")
                             and r.attrib["Id"] in destinos), None)
        cadenas = []
        if ruta_cadenas is not None:
            cadenas = [_texto_enriquecido(si) for si in
                       ET.fromstring(paquete.read(ruta_cadenas)).findall("{*}si")]
        datos = {}
        for hoja in libro.findall("{*}sheets/{*}sheet"):
            nombre = hoja.attrib["name"]
            enlace = next(valor for clave, valor in hoja.attrib.items() if clave.endswith("}id"))
            datos[nombre] = _leer_hoja(ET.fromstring(paquete.read(destinos[enlace])), nombre, cadenas)
    return datos


def _por_celda(registro):
    celdas = {v["celda"]: v for v in registro.values() if isinstance(v, dict) and "celda" in v}
    celdas.update(registro.get("celdas", {}))
    celdas.update(registro.get("celdas_sin_encabezado", {}))
    return celdas


def _validar_referencias(filas, celdas, hallazgos):
    def indice(hoja, columnas):
        return {tuple(fila.get(col) for col in columnas) for fila in filas.get(hoja, {}).values()}

    def verificar(origen, numero, columna, destino, existe, criterio):
        if not existe:
            _hallazgo(hallazgos, "referencia_no_resuelta", origen, f"{columna}{numero}",
                       f"Sin coincidencia en {destino} por {criterio}.")

    fuentes = indice("Fuentes", "A")
    catalogo = indice("Catalogo", "A")
    apu = indice("APU", "A")
    insumos = indice("Insumos", "D")
    historial = {(f.get("A"), f"{f.get('B')}!{f.get('C')}", f.get("D"))
                 for f in filas.get("Historial", {}).values()}
    inventario = {(f.get("A"), f"{f.get('B')}!{f.get('C')}")
                  for f in filas.get("Formulas", {}).values()}

    for hoja, columna in COLUMNAS_FUENTE.items():
        for numero, fila in filas.get(hoja, {}).items():
            fuente = fila.get(columna)
            if hoja == "Hallazgos":
                # Solo identificadores literales explícitos; las notas se copian íntegras.
                codigos = re.findall(r"\bF[0-9]+\b", fuente) if isinstance(fuente, str) else []
            else:
                codigos = [fuente] if fuente else []
            if codigos:
                verificar(hoja, numero, columna, "Fuentes",
                          all((codigo,) in fuentes for codigo in codigos), "ID de fuente")

    for numero, fila in filas.get("Cotizador", {}).items():
        if fila.get("A"):
            verificar("Cotizador", numero, "A", "Catalogo", (fila["A"],) in catalogo, "ID concepto")
    for numero, fila in filas.get("Catalogo", {}).items():
        if fila.get("E") == "APU directo":
            verificar("Catalogo", numero, "A", "APU", (fila.get("A"),) in apu, "ID APU")
        elif fila.get("E") == "Precio de venta":
            clave = fila.get("H"), fila.get("I"), fila.get("B")
            verificar("Catalogo", numero, "I", "Historial", clave in historial,
                      "fuente, hoja / celda y código")
    for numero, fila in filas.get("APU", {}).items():
        verificar("APU", numero, "P", "Formulas", (fila.get("O"), fila.get("P")) in inventario,
                  "fuente y hoja / celda original")
    for numero, fila in filas.get("Recetas", {}).items():
        if fila.get("A"):
            verificar("Recetas", numero, "A", "APU", (fila["A"],) in apu, "ID APU")
        if fila.get("B") == "MATERIALES" and fila.get("C"):
            verificar("Recetas", numero, "C", "Insumos", (fila["C"],) in insumos,
                      "código de material")
        if fila.get("N"):
            verificar("Recetas", numero, "M", "Formulas",
                      (fila.get("L"), fila.get("M")) in inventario, "fuente y celda original")

    for hoja, por_direccion in celdas.items():
        for direccion, celda in por_direccion.items():
            formula = celda.get("formula")
            if not formula:
                continue
            sin_literales = re.sub(r'"(?:[^"]|"")*"', '""', formula)
            for destino, simple, col1, fila1, col2, fila2 in set(REFERENCIA.findall(sin_literales)):
                nombre = destino or simple
                extremos = [col1 + fila1] + ([col2 + fila2] if col2 else [])
                if not all(extremo in celdas.get(nombre, {}) for extremo in extremos):
                    _hallazgo(hallazgos, "referencia_no_resuelta", hoja, direccion,
                               "Referencia a hoja o celda de destino sin correspondencia.")


def validar_catalogo(datos):
    """Devuelve hallazgos sin propagar errores de estructura ni imprimir datos."""
    hallazgos = []
    try:
        if tuple(datos) != tuple(ESQUEMA):
            _hallazgo(hallazgos, "orden_hojas", "Libro", None, "Conjunto u orden de hojas inesperado.")
        filas = {}
        celdas = {}
        for hoja, (fila_encabezado, esperados) in ESQUEMA.items():
            if hoja not in datos:
                _hallazgo(hallazgos, "hoja_faltante", hoja, None, "Hoja esperada ausente.")
                continue
            seccion = datos[hoja]
            hallazgos.extend(seccion["hallazgos_lectura"])
            encabezados = seccion["encabezados"]
            celdas[hoja] = {c: {"celda": c, "valor": v} for c, v in encabezados.items()}
            ubicaciones = {f"{chr(65 + i)}{fila_encabezado}": v for i, v in enumerate(esperados)}
            for celda in dict.fromkeys((*ubicaciones, *encabezados)):
                if encabezados.get(celda) != ubicaciones.get(celda) or celda not in ubicaciones:
                    esperado = ubicaciones.get(celda)
                    _hallazgo(hallazgos, "encabezado", hoja, celda,
                               f"Se esperaba «{esperado}»." if esperado else "Encabezado adicional.")
            filas[hoja] = {}
            claves = {}
            adicionales = seccion["filas_adicionales"]
            for registro in [*seccion["registros"], *adicionales]:
                numero = registro["fila"]
                celdas_fila = _por_celda(registro)
                celdas[hoja].update(celdas_fila)
                valores = {_columna(c): _valor(v) for c, v in celdas_fila.items()}
                for celda, contenido in celdas_fila.items():
                    if "formula" in contenido and contenido["valor_guardado"] is None:
                        _hallazgo(hallazgos, "formula_sin_valor_guardado", hoja, celda,
                                   "Fórmula activa sin resultado guardado.")
                    columna = _columna(celda)
                    numerica = columna in NUMERICAS.get(hoja, "") and numero > fila_encabezado
                    numerica |= (hoja == "Cotizador" and celda in {"B5", "B6", "B7", "B8"})
                    valor = valores[columna]
                    if numerica and isinstance(valor, str) and NUMERO_TEXTO.fullmatch(valor.strip()):
                        _hallazgo(hallazgos, "numero_como_texto", hoja, celda,
                                   "Valor numérico almacenado como texto.")
                if "celdas" in registro:
                    continue
                filas[hoja][numero] = valores
                columnas = REQUERIDOS.get(hoja, ())
                plantilla = hoja == "Cotizador" and not valores.get("A")
                for columna in columnas:
                    valor = valores.get(columna)
                    if valor is None or isinstance(valor, str) and not valor.strip():
                        etiqueta = esperados[ord(columna) - 65]
                        detalle = " Fila de plantilla sin ID capturado." if plantilla else ""
                        _hallazgo(hallazgos, "campo_faltante", hoja, f"{columna}{numero}",
                                   f"Campo vacío «{etiqueta}».{detalle}")
                columnas_clave = CLAVES.get(hoja, "")
                if columnas_clave:
                    clave = tuple(valores.get(c) for c in columnas_clave)
                    if all(v is not None and v != "" for v in clave):
                        celda = f"{columnas_clave[0]}{numero}"
                        if clave in claves:
                            _hallazgo(hallazgos, "clave_duplicada", hoja, celda,
                                       f"Clave duplicada. Primera aparición en {claves[clave]}.")
                        else:
                            claves[clave] = celda
                if hoja == "Formulas" and valores.get("D") and valores.get("E") is None:
                    _hallazgo(hallazgos, "formula_historica_sin_valor", hoja, f"E{numero}",
                               "Fórmula histórica inventariada sin resultado guardado.")
        _validar_referencias(filas, celdas, hallazgos)
    except (AttributeError, KeyError, TypeError, ValueError):
        _hallazgo(hallazgos, "estructura_invalida", "Libro", None,
                   "La estructura de datos impidió completar la validación.")
    return hallazgos


if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Libro: se esperaba una sola ruta XLSX.")
        raise SystemExit(2)
    ruta = sys.argv[1] if len(sys.argv) == 2 else posixpath.join(
        posixpath.dirname(__file__), ARCHIVO
    )
    try:
        catalogo = cargar_catalogo(ruta)
    except (BadZipFile, ET.ParseError, OSError, KeyError, ValueError, StopIteration):
        print("Libro: no se pudo leer el XLSX.")
        raise SystemExit(1)
    for nombre in ESQUEMA:
        print(f"{nombre}: {len(catalogo.get(nombre, {}).get('registros', []))}")
    for hallazgo in validar_catalogo(catalogo):
        print(f"{hallazgo['hoja']} {hallazgo['celda'] or '—'}: {hallazgo['mensaje']}")
