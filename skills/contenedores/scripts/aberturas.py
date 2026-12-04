"""python3 aberturas.py aberturas.json"""
import json, pathlib, sys
from decimal import Decimal as D, InvalidOperation

T = json.loads((pathlib.Path(__file__).parent.parent / 'datos' / 'contenedores.json').read_text())['tipos']

def calcular(p):
    t = T.get(p.get('tipo'))
    if not t:
        return 'Tipo desconocido. Usa: ' + ', '.join(T), 2
    largo, ancho, alto = (D(str(x)) for x in t['exterior'])
    caras, filas, faltan, perimetro = {}, [], [], D(0)
    for a in p.get('aberturas') or []:
        cara = str(a.get('cara', ''))
        if not cara.startswith(('lateral', 'cabecera', 'techo', 'piso')):
            faltan.append(f"{a.get('nombre')}: cara debe empezar con lateral, cabecera, techo o piso"); continue
        try:
            w, h, c = (D(str(a[k])) for k in ('ancho_m', 'alto_m', 'cantidad'))
            assert w > 0 and h > 0 and c > 0 and c == int(c)
        except (KeyError, InvalidOperation, AssertionError, ValueError, OverflowError):
            faltan.append(f"{a.get('nombre')}: ancho, alto y cantidad"); continue
        W, H = {'lateral': (largo, alto), 'cabecera': (ancho, alto), 'techo': (largo, ancho), 'piso': (largo, ancho)}[cara.split('-')[0]]
        if w > W or h > H:
            faltan.append(f"{a.get('nombre')}: no cabe en {cara} ({W} x {H} m nominal)"); continue
        per, area = 2 * (w + h) * c, w * h * c
        perimetro += per
        caras[cara] = (caras.get(cara, (D(0), None))[0] + area, W * H)
        caso = a.get('caso', 'unknown')
        if caso in ('A', 'B') and not a.get('base_tecnica'):
            caso = 'unknown (sin base técnica)'
        filas.append(f"| {a.get('nombre')} | {cara} | {c} × {w} × {h} | {per:.2f} | {area:.2f} | {caso} |")
    out = ['| Abertura | Cara | Cant × ancho × alto | Corte ml | Área m² | Caso |', '|---|---|---|---|---|---|', *filas, '', f'Perímetro de corte: {perimetro:.2f} ml' + (' (PARCIAL)' if faltan else '')]
    for cara, (area, total) in sorted(caras.items()):
        out.append(f'{cara}: abierto {area:.2f} de {total:.2f} m² nominales ({area / total * 100:.0f} %)' + (' — EXCEDE LA CARA' if area > total else ''))
    if faltan:
        out.append('Falta o revisar: ' + '; '.join(faltan))
    out.append('REQUIERE REVISIÓN ESTRUCTURAL. Este cálculo es geometría, no resistencia; no revisa traslapes ni distancias a postes.')
    return '\n'.join(out), 2 if faltan or not filas else 0

if __name__ == '__main__':
    t, c = calcular(json.load(open(sys.argv[1], encoding='utf-8')))
    print(t); sys.exit(c)
