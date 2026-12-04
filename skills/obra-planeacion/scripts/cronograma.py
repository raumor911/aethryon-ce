"""python3 cronograma.py plan.json"""
import datetime as dt, json, sys

def calcular(p):
    try:
        T = {t['id']: t for t in p['tareas']}
        habiles = set(p['dias_habiles']); inicio = dt.date.fromisoformat(p['inicio'])
        assert T and len(T) == len(p['tareas']), 'ids repetidos o sin tareas'
        assert habiles and habiles <= set(range(7)), 'dias_habiles: 0 a 6'
        for t in T.values():
            assert type(t['dias']) is int and 0 < t['dias'] <= 2000, f"{t['id']}: dias (entero positivo)"
            assert set(t.get('depende', [])) <= set(T), f"{t['id']}: depende de una tarea que no existe"
        orden, hechas = [], set()
        while len(orden) < len(T):
            listas = [i for i in T if i not in hechas and set(T[i].get('depende', [])) <= hechas]
            assert listas, 'dependencias en círculo'
            orden += listas; hechas |= set(listas)
    except (KeyError, TypeError, ValueError, AssertionError) as e:
        return f'NO SE CALCULÓ: {e}', 2
    ini, fin = {}, {}
    for i in orden:
        ini[i] = max((fin[d] for d in T[i].get('depende', [])), default=0); fin[i] = ini[i] + T[i]['dias']
    total = max(fin.values()); tarde = {}
    for i in reversed(orden):
        tarde[i] = min((tarde[s] - T[s]['dias'] for s in orden if i in T[s].get('depende', [])), default=total)
    def fecha(k):
        d, n = inicio, -1
        while True:
            if d.weekday() in habiles:
                n += 1
                if n == k:
                    return d
            d += dt.timedelta(1)
    out = ['| ID | Tarea | Días | Inicio | Fin | Holgura |', '|---|---|---|---|---|---|']
    for i in orden:
        h = tarde[i] - fin[i]
        out.append(f"| {i} | {T[i].get('nombre', '')} | {T[i]['dias']} | {fecha(ini[i])} | {fecha(fin[i] - 1)} | {'CRÍTICA' if h == 0 else h} |")
    out += ['', f'Duración: {total} días hábiles · Termina {fecha(total - 1)}', 'Sin festivos, clima, recursos compartidos ni probabilidad: es un plan, no una promesa.']
    return '\n'.join(out), 0

if __name__ == '__main__':
    t, c = calcular(json.load(open(sys.argv[1], encoding='utf-8')))
    print(t); sys.exit(c)
