"""python3 areas.py programa.json"""
import json, sys
from decimal import Decimal as D, InvalidOperation

def n(v):
    try:
        x = D(str(v))
    except InvalidOperation:
        return None
    return x if x.is_finite() and x > 0 else None

def calcular(p):
    filas, faltan, util = [], [], D(0)
    for e in p.get('espacios') or []:
        c = n(e.get('cantidad'))
        a = n(e.get('area_m2'))
        if a is None and n(e.get('largo_m')) and n(e.get('ancho_m')):
            a = n(e['largo_m']) * n(e['ancho_m'])
        if c is None or a is None:
            faltan.append(f"{e.get('nombre')}: cantidad o medidas")
            continue
        util += a * c
        filas.append(f"| {e.get('nombre')} | {c} | {a:.2f} | {a * c:.2f} |")
    circ = p.get('circulacion_porcentaje')
    circ = None if circ in (None, '') else D(str(circ))
    if circ is None or not circ.is_finite() or circ < 0:
        faltan.append('circulacion_porcentaje')
    out = ['| Espacio | Cant. | m² c/u | m² |', '|---|---|---|---|', *filas, '', f'Área útil capturada: {util:.2f} m²']
    if faltan or not filas:
        return '\n'.join(out + ['Total: unknown. Falta: ' + '; '.join(faltan or ['espacios'])]), 2
    total = util * (1 + circ / 100)
    out.append(f'Con circulación {circ} %: {total:.2f} m²')
    disp = n(p.get('area_disponible_m2'))
    if disp is None:
        out.append('Área disponible: unknown (no se puede decir si cabe).')
    else:
        out.append(f'Disponible {disp:.2f} m² · ' + (f'sobran {disp - total:.2f} m²' if disp >= total else f'FALTAN {total - disp:.2f} m²'))
        out.append('Caber por área no garantiza que quepa por forma: dibujar la planta.')
    return '\n'.join(out), 0

if __name__ == '__main__':
    t, c = calcular(json.load(open(sys.argv[1], encoding='utf-8')))
    print(t); sys.exit(c)
