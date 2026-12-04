"""python3 normativa.py --municipio X --estado Y --tag food_service"""
import argparse, json, pathlib, sys
AQUI = pathlib.Path(__file__).resolve().parent
MOTOR = AQUI if (AQUI / 'compliance.py').exists() else AQUI.parents[2] / 'forgaryon' / 'motor' / 'FORGARYON_Claude_v2_3_1'
sys.path.append(str(MOTOR))
from compliance import assess
REGLAS = json.loads((MOTOR / 'regulatory_rules.json').read_text(encoding='utf-8'))

def revisar(municipio, estado, tags):
    validas = {t for r in REGLAS['rules'] for t in r['trigger_tags']}
    malas = [t for t in tags if t not in validas]
    if malas:
        return f"Etiqueta desconocida: {', '.join(malas)}. Válidas: {', '.join(sorted(validas))}", 2
    r = assess({'regulatory_scope': {'jurisdiction': {'country': 'MX', 'state': estado, 'municipality': municipio}, 'use_cases': tags}, 'evidence': []}, REGLAS['rules'])
    por_id = {x['id']: x for x in REGLAS['rules']}
    out = [f"# Pendientes normativos · {municipio or 'municipio unknown'}, {estado or 'estado unknown'}", f"Estado: {r['status']} · reglas {REGLAS['version']}", '']
    for f in r['rules']:
        out += [f"## {f['rule_id']} — por verificar", f"Revisar: {', '.join(por_id[f['rule_id']]['checks'])}", f"Fuente: {f['source']}", f"Alcance: {f['scope_note']}", '']
    out.append('Lista parcial. No es dictamen, licencia ni cumplimiento.')
    return '\n'.join(out), 0

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--municipio'); p.add_argument('--estado'); p.add_argument('--tag', action='append', default=[])
    a = p.parse_args(); t, c = revisar(a.municipio, a.estado, a.tag); print(t); sys.exit(c)
