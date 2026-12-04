"""python3 medidas.py medidas.csv  — resume el CSV exportado desde AutoCAD o SketchUp.

Columnas: capa,tipo,longitud_m,area_m2
"""
import csv, json, math, sys
from decimal import Decimal as D


def resumir(filas, origen):
    tot, malas = {}, 0
    for f in filas:
        capa = (f.get('capa') or '').strip()
        algo = False
        for col, unidad in (('longitud_m', 'm'), ('area_m2', 'm2')):
            v = (f.get(col) or '').strip()
            if not v:
                continue
            try:
                x = float(v)
                assert math.isfinite(x) and x >= 0
            except (ValueError, AssertionError):
                continue
            k = (capa or 'SIN CAPA', unidad)
            tot[k] = (tot.get(k, (D(0), 0))[0] + D(v), tot.get(k, (D(0), 0))[1] + 1); algo = True
        malas += not algo
    if not tot:
        return 'NO HAY MEDIDAS: revisa columnas capa,tipo,longitud_m,area_m2.', None, 2
    out = ['| Capa o etiqueta | Cantidad | Unidad | Objetos |', '|---|---|---|---|']
    renglones = []
    for (capa, u), (s, n) in sorted(tot.items()):
        out.append(f'| {capa} | {s:.3f} | {u} | {n} |')
        renglones.append({'concepto': capa, 'origen': origen, 'generador': {'kind': 'manual', 'value': str(round(s, 3)), 'unit': u}})
    if malas:
        out.append(f'{malas} renglones sin medida válida: NO están sumados.')
    out.append('Revisar unidades del dibujo, objetos duplicados y capas apagadas antes de cotizar. En SketchUp, un sólido suma sus dos caras.')
    return '\n'.join(out), {'renglones': renglones}, 2 if malas else 0


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8-sig', errors='replace', newline='') as fh:
        texto, gen, codigo = resumir(list(csv.DictReader(fh)), 'exportado de CAD: ' + sys.argv[1])
    print(texto)
    if gen:
        with open('generadores.json', 'w', encoding='utf-8') as fh:
            json.dump(gen, fh, ensure_ascii=False, indent=2)
        print('Creado generadores.json (para la skill cuantificacion).')
    sys.exit(codigo)
