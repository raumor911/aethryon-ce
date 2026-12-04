"""python3 cargas.py equipos.json"""
import json, pathlib, sys
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.append(str(AQUI if (AQUI / 'math_tools.py').exists() else AQUI.parents[2] / 'forgaryon' / 'motor' / 'FORGARYON_Claude_v2_3_1'))
from math_tools import electrical

def calcular(p):
    try:
        if not p.get('equipment'):
            raise ValueError('sin equipos')
        r = electrical(p['equipment'])
    except (ValueError, KeyError, TypeError, ArithmeticError) as e:
        return f'NO SE CALCULÓ, falta o está mal un dato: {e}', 2
    return (f"Conectada {r['connected_kw']} kW · Demanda del escenario {r['scenario_demand_kw']} kW · Energía {r['daily_kwh']} kWh/día\n"
            'Solo escenario: sin conductores, protecciones, arranque, factor de potencia ni dictamen.'), 0

if __name__ == '__main__':
    t, c = calcular(json.load(open(sys.argv[1], encoding='utf-8')))
    print(t); sys.exit(c)
