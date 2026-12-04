"""python3 comparativo.py comparativo.json"""
import json, sys
from decimal import Decimal as D, InvalidOperation

def calcular(p):
    grupos, fuera = {}, []
    for o in p.get('opciones') or []:
        try:
            precio, cont = D(str(o['precio'])), D(str(o['contenido']))
            assert precio > 0 and cont > 0 and o['base'] in ('net', 'gross') and o.get('fecha') and o.get('fuente')
            if o['base'] == 'gross':
                iva = D(str(o['iva_porcentaje'])); assert iva >= 0
                precio /= 1 + iva / 100
            flete = o.get('flete_neto')
            flete = None if flete in (None, '') else D(str(flete))
            assert flete is None or flete >= 0
        except (KeyError, InvalidOperation, AssertionError, TypeError):
            fuera.append(f"{o.get('proveedor')}: falta precio, contenido, base, IVA, fecha o fuente"); continue
        clave = (str(o.get('especificacion', '')).strip().lower(), str(o.get('unidad', '')).strip().lower())
        grupos.setdefault(clave, []).append((precio / cont, None if flete is None else (precio + flete) / cont, o))
    out = []
    for (esp, u), filas in grupos.items():
        out += [f'## {esp} (por {u}, sin IVA)', '| Proveedor | Sin flete | Con flete (por presentación) | Fecha | Fuente |', '|---|---|---|---|---|']
        for sin, con, o in sorted(filas, key=lambda f: (f[1] is None, f[1] or f[0])):
            out.append(f"| {o['proveedor']} | {sin:.2f} | {'unknown' if con is None else format(con, '.2f')} | {o['fecha']} | {o['fuente']} |")
        if any(f[1] is None for f in filas):
            out.append('Hay fletes unknown: el orden NO es concluyente.')
        out.append('')
    if len(grupos) > 1:
        out.append('Grupos distintos (especificación o unidad) no son comparables entre sí.')
    if fuera:
        out.append('FUERA DE COMPARACIÓN: ' + '; '.join(fuera))
    return '\n'.join(out), 2 if fuera or not grupos else 0

if __name__ == '__main__':
    t, c = calcular(json.load(open(sys.argv[1], encoding='utf-8')))
    print(t); sys.exit(c)
