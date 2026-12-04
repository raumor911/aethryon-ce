"""python3 generadores.py generadores.json"""
import json, pathlib, sys
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.append(str(AQUI if (AQUI / 'engine.py').exists() else AQUI.parents[2] / 'forgaryon' / 'motor' / 'FORGARYON_Claude_v2_3_1'))
from engine import quantity

def calcular(p):
    out, faltan, tot = ['| Concepto | Cantidad | Unidad | Origen |', '|---|---|---|---|'], [], {}
    for r in p.get('renglones') or []:
        try:
            if not str(r.get('origen') or '').strip():
                raise ValueError('falta origen')
            q, u = quantity(r['generador'])
        except (ValueError, KeyError, TypeError, ArithmeticError) as e:
            faltan.append(f"{r.get('concepto')}: {e}"); continue
        tot[u] = tot.get(u, 0) + q
        out.append(f"| {r.get('concepto')} | {q:.3f} | {u} | {r['origen']} |")
    out += ['', 'Suma por unidad (solo informativa): ' + ', '.join(f'{v:.3f} {u}' for u, v in tot.items())]
    if faltan:
        out.append('SIN CALCULAR: ' + '; '.join(faltan))
    return '\n'.join(out), 2 if faltan or not tot else 0

if __name__ == '__main__':
    t, c = calcular(json.load(open(sys.argv[1], encoding='utf-8')))
    print(t); sys.exit(c)
