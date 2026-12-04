"""python3 dxf_contenedor.py dibujo.json salida.dxf — alzados, techo y piso en DXF R12, en metros."""
import json, pathlib, sys
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.append(str(AQUI if (AQUI / 'geometria.py').exists() else AQUI.parents[1] / 'compartido'))
from geometria import modelo, limpio, Falta, CARAS

CAPAS = {'CE-CONTORNO': 7, 'CE-ABERTURA': 1, 'CE-TEXTO': 3}


def dxf(p):
    L, A, H, caras = modelo(p)
    e = []

    def g(*pares):
        for i in range(0, len(pares), 2):
            e.extend((str(pares[i]), str(pares[i + 1])))

    def rect(capa, x, y, w, h):
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
            g(0, 'LINE', 8, capa, 10, f'{a:.4f}', 20, f'{b:.4f}', 30, 0, 11, f'{c:.4f}', 21, f'{d:.4f}', 31, 0)

    def texto(x, y, t, alto=0.12):
        g(0, 'TEXT', 8, 'CE-TEXTO', 10, f'{x:.4f}', 20, f'{y:.4f}', 30, 0, 40, alto, 1, limpio(t))

    g(0, 'SECTION', 2, 'HEADER', 9, '$ACADVER', 1, 'AC1009', 9, '$INSUNITS', 70, 6, 0, 'ENDSEC')
    g(0, 'SECTION', 2, 'TABLES', 0, 'TABLE', 2, 'LAYER', 70, len(CAPAS))
    for capa, color in CAPAS.items():
        g(0, 'LAYER', 2, capa, 70, 0, 62, color, 6, 'CONTINUOUS')
    g(0, 'ENDTAB', 0, 'ENDSEC', 0, 'SECTION', 2, 'ENTITIES')
    y0 = 0.0
    for nombre in CARAS:
        c = caras[nombre]
        rect('CE-CONTORNO', 0, y0, c['w'], c['h'])
        texto(0, y0 + c['h'] + 0.15, f"{nombre.upper()}  {c['w']} x {c['h']} m", 0.18)
        for o in c['huecos']:
            rect('CE-ABERTURA', o['x'], y0 + o['y'], o['w'], o['h'])
            texto(o['x'] + 0.05, y0 + o['y'] + o['h'] / 2, f"{o['nombre']} {o['w']}x{o['h']}")
            texto(o['x'] + 0.05, y0 + o['y'] + o['h'] / 2 - 0.18, f"x={o['x']} base={o['y']}", 0.09)
        y0 -= max(c['h'], 2.4) + 1.2
    texto(0, y0, 'PRELIMINAR. Medidas nominales ISO exteriores. Sin corrugado, postes, marcos ni refuerzos.', 0.15)
    texto(0, y0 - 0.3, 'No apto para fabricacion. Requiere verificacion en sitio y revision estructural.', 0.15)
    g(0, 'ENDSEC', 0, 'EOF')
    return '\r\n'.join(e) + '\r\n', caras


def main(entrada, salida):
    try:
        texto, caras = dxf(json.loads(pathlib.Path(entrada).read_text(encoding='utf-8')))
    except (Falta, ValueError, OSError) as ex:
        print('NO SE DIBUJÓ. Falta o está mal:', ex); return 2
    pathlib.Path(salida).write_text(texto, encoding='ascii')
    print('DXF creado:', salida, '| unidades: metros')
    for n, c in caras.items():
        for o in c['huecos']:
            if o['borde']:
                print(f"Aviso: {o['nombre']} toca el borde de {n}; afecta marco o poste.")
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:3]))
