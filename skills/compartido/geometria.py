"""Geometría de contenedor con aberturas, común a AutoCAD y SketchUp. Metros."""
import json, math, pathlib, re

AQUI = pathlib.Path(__file__).resolve().parent
_DATOS = AQUI.parent / 'datos' / 'contenedores.json'          # dentro del ZIP
if not _DATOS.exists():                                        # dentro del repositorio
    _DATOS = AQUI.parent / 'contenedores' / 'datos' / 'contenedores.json'
TIPOS = json.loads(_DATOS.read_text(encoding='utf-8'))['tipos']
CARAS = ('lateral-1', 'lateral-2', 'cabecera-1', 'cabecera-2', 'techo', 'piso')


class Falta(ValueError):
    pass


def _num(v, campo, positivo=True):
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise Falta(campo)
    if isinstance(v, bool) or not math.isfinite(x) or x < 0 or (positivo and x == 0):
        raise Falta(campo)
    return x


def modelo(p):
    """Devuelve (largo, ancho, alto, caras). Falla con la lista completa de lo que falta o no cabe."""
    t = TIPOS.get(p.get('tipo'))
    if not t:
        raise Falta('tipo debe ser: ' + ', '.join(TIPOS))
    L, A, H = t['exterior']
    tam = {'lateral-1': (L, H), 'lateral-2': (L, H), 'cabecera-1': (A, H), 'cabecera-2': (A, H), 'techo': (L, A), 'piso': (L, A)}
    caras = {c: {'w': tam[c][0], 'h': tam[c][1], 'huecos': []} for c in CARAS}
    mal = []
    for i, a in enumerate(p.get('aberturas') or [], 1):
        nombre = ' '.join(str(a.get('nombre') or f'abertura {i}').split())
        cara = a.get('cara')
        if cara not in caras:
            mal.append(f'{nombre}: cara debe ser ' + ', '.join(CARAS)); continue
        try:
            x = _num(a.get('x_m'), f'{nombre}: x_m (desde la esquina izquierda vista de fuera)', False)
            y = _num(a.get('base_m'), f'{nombre}: base_m (desde abajo de la cara)', False)
            w = _num(a.get('ancho_m'), f'{nombre}: ancho_m')
            h = _num(a.get('alto_m'), f'{nombre}: alto_m')
            n = _num(a.get('cantidad', 1), f'{nombre}: cantidad')
        except Falta as e:
            mal.append(str(e)); continue
        if n != 1:
            mal.append(f'{nombre}: para dibujar, una entrada por abertura con su posición (cantidad 1)'); continue
        c = caras[cara]
        if x + w > c['w'] + 1e-9 or y + h > c['h'] + 1e-9:
            mal.append(f"{nombre}: se sale de {cara} ({c['w']} x {c['h']} m)"); continue
        for o in c['huecos']:
            if x < o['x'] + o['w'] - 1e-9 and o['x'] < x + w - 1e-9 and y < o['y'] + o['h'] - 1e-9 and o['y'] < y + h - 1e-9:
                mal.append(f"{nombre}: se encima con {o['nombre']} en {cara}")
        c['huecos'].append({'nombre': nombre, 'x': x, 'y': y, 'w': w, 'h': h,
                            'borde': x <= 1e-9 or y <= 1e-9 or x + w >= c['w'] - 1e-9 or y + h >= c['h'] - 1e-9})
    if mal:
        raise Falta('; '.join(mal))
    return L, A, H, caras


def limpio(t):
    """Texto ASCII seguro para nombres dentro de archivos CAD."""
    import unicodedata
    t = ''.join(c for c in unicodedata.normalize('NFD', str(t)) if ord(c) < 128)
    return re.sub(r'[^A-Za-z0-9 .,_/()x-]', '', t)[:80]
