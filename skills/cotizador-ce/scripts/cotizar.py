#!/usr/bin/env python3
"""Preliminar CE en un solo comando. El modelo solo captura datos; aquí se calcula.

  python3 cotizar.py buscar "puerta abatible"
  python3 cotizar.py plantilla pedido.json
  python3 cotizar.py calcular pedido.json
  python3 cotizar.py comparar base.json alternativa.json
"""
import datetime, json, pathlib, sys, unicodedata
from decimal import Decimal as D, InvalidOperation, ROUND_HALF_UP

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
# En el ZIP el motor viaja junto al script; en el repositorio se usa la copia única de forgaryon/.
if not (AQUI / 'engine.py').exists():
    sys.path.append(str(AQUI.parents[2] / 'forgaryon' / 'motor' / 'FORGARYON_Claude_v2_3_1'))
from engine import run, fingerprint  # noqa: E402

CAT = json.loads((AQUI.parent / 'datos' / 'catalogo.json').read_text(encoding='utf-8'))
APU = {a['id']: a for a in CAT['apus']}
REF = {r['id']: r for r in CAT['referencias']}


class Falta(ValueError):
    pass


def llano(t):
    return ''.join(c for c in unicodedata.normalize('NFD', str(t).lower()) if not unicodedata.combining(c))


def mxn(v):
    return f"${D(str(v)).quantize(D('0.01'), ROUND_HALF_UP):,}"


def buscar(texto, n=8):
    palabras = [p for p in llano(texto).split() if len(p) > 2] or [llano(texto)]
    filas = []
    for tipo, lista in (('APU', CAT['apus']), ('REF', CAT['referencias'])):
        for x in lista:
            base = llano(x['codigo'] + ' ' + x['descripcion'])
            puntos = sum(p.rstrip('s') in base for p in palabras)
            if puntos:
                filas.append((puntos, tipo == 'APU', tipo, x))
    filas.sort(key=lambda f: (f[0], f[1]), reverse=True)
    if not filas:
        print('SIN COINCIDENCIAS. Registra el concepto en "faltantes". No inventes precio.')
    for _, _, tipo, x in filas[:n]:
        precio = x['directo'] if tipo == 'APU' else x['precio_venta_sin_iva']
        base = 'costo directo' if tipo == 'APU' else 'venta histórica s/IVA'
        aviso = ' | APU NO CONCILIADO' if tipo == 'APU' and x['conciliado'] != 'YES' else ''
        print(f"{x['id']} [{x['unidad']}] {mxn(precio)} ({base}){aviso}\n  {x['descripcion'][:170]}")


PLANTILLA = {
    "proyecto": "CE-PRE-001",
    "descripcion": "",
    "municipio": None,
    "estado": None,
    "presupuesto_cliente_con_iva": None,
    "indirectos_porcentaje": None,
    "financiamiento_mxn": None,
    "riesgo_mxn": None,
    "iva_porcentaje": None,
    "partidas": [{"id": "APU-001", "cantidad": None, "origen_cantidad": ""}],
    "faltantes": [{"concepto": "", "razon": ""}],
}


def numero(v, campo, positivo=False):
    if v is None or v == '' or isinstance(v, bool):
        raise Falta(campo)
    try:
        n = D(str(v))
    except InvalidOperation:
        raise Falta(campo + ' (no es un número)')
    if not n.is_finite() or n < 0 or (positivo and n == 0):
        raise Falta(campo + ' (debe ser positivo)')
    return n


def proyecto_motor(p, filas):
    hoy = datetime.date.today().isoformat()
    evid, precios, lineas = [], [], []
    for i, (a, cant, origen) in enumerate(filas, 1):
        ev = f'EV{i}'
        evid.append({'id': ev, 'source': a['fuente'], 'locator': a['id'], 'status': 'historical',
                     'note': 'Cantidad: ' + origen})
        recursos = []
        for clave, categoria in (('materiales', 'material'), ('mano_obra', 'labor'), ('equipo', 'equipment')):
            if not a[clave]:
                continue
            pid = f'P{i}-{categoria}'
            precios.append({'id': pid, 'amount': str(a[clave]), 'purchase_unit': a['unidad'], 'content': '1',
                            'content_unit': a['unidad'], 'source': a['fuente'], 'date': hoy, 'currency': 'MXN',
                            'tax_basis': 'net', 'vat': '0', 'spec_expected': a['codigo'],
                            'spec_observed': a['codigo'], 'match': 'exact', 'stock': 'unverified',
                            'freight_status': 'not_included', 'freight': '0', 'nonrecoverable': '0',
                            'evidence_id': ev,
                            'date_basis': 'fecha de cálculo; el precio es histórico y no está revalidado'})
            recursos.append({'id': pid, 'category': categoria, 'price_id': pid, 'unit': a['unidad'],
                             'mode': 'consumption', 'consumption': '1', 'waste': '0'})
        lineas.append({'id': f'L{i}', 'description': a['descripcion'], 'scope': 'included', 'unit': a['unidad'],
                       'generator': {'kind': 'manual', 'value': str(cant), 'unit': a['unidad']},
                       'evidence_id': ev, 'coverage': [f'L{i}'], 'cost_basis': 'direct',
                       'resources': recursos})
    presupuesto = p.get('presupuesto_cliente_con_iva')
    return {
        'schema_version': '2.3.0', 'project_id': p['proyecto'], 'scope_version': '1', 'date': hoy,
        'currency': 'MXN', 'purpose': 'new_quote',
        'budget': None if presupuesto in (None, '') else str(presupuesto),
        'budget_basis': 'gross', 'estimate_stage': 'preliminary',
        'design': {'basis': p.get('descripcion') or 'Preliminar sin diseño confirmado', 'status': 'provisional',
                   'required_coverage': [], 'issues': [{'id': 'REVISION', 'status': 'pending',
                                                        'detail': 'Falta revisión de arquitecto'}]},
        'evidence': evid, 'prices': precios, 'lines': lineas, 'essential_coverage': [],
        'commercial': {'commercial_model': 'standard_company',
                       'indirect_rate': str(numero(p.get('indirectos_porcentaje'), 'indirectos_porcentaje') / 100),
                       'indirect_fixed': '0',
                       'finance_fixed': str(numero(p.get('financiamiento_mxn'), 'financiamiento_mxn')),
                       'risk_fixed': str(numero(p.get('riesgo_mxn'), 'riesgo_mxn')),
                       'profit_mode': 'markup', 'profit_rate': '0.40', 'commission_rate': '0',
                       'vat': str(numero(p.get('iva_porcentaje'), 'iva_porcentaje') / 100)},
        'regulatory_scope': {'jurisdiction': {'country': 'MX', 'state': p.get('estado'),
                                              'municipality': p.get('municipio')},
                             'use_cases': [], 'processes': [], 'hazards': [], 'features': [],
                             'declared_processes_complete': False, 'declared_hazards_complete': False,
                             'rule_reviews': [], 'checks': [], 'material_zones': []},
        'responsible_approval': False, 'price_review_approved': False, 'budget_overrun_approval': False,
    }


def calcular(p, info=None):
    """Devuelve (texto_del_reporte, codigo_de_salida). info recibe el total y lo incompleto."""
    faltan, motor, refs, vistos = [], [], [], set()
    for k in ('indirectos_porcentaje', 'financiamiento_mxn', 'riesgo_mxn', 'iva_porcentaje'):
        try:
            numero(p.get(k), k)
        except Falta as e:
            faltan.append(str(e))
    if not p.get('proyecto'):
        faltan.append('proyecto')
    for x in p.get('partidas') or []:
        i = x.get('id')
        if i in vistos:
            faltan.append(f'{i} repetida: suma las cantidades en una sola partida')
            continue
        vistos.add(i)
        item = APU.get(i) or REF.get(i)
        if not item:
            faltan.append(f'{i}: no existe en el catálogo (usa "buscar")')
            continue
        try:
            cant = numero(x.get('cantidad'), f'cantidad de {i}', True)
        except Falta as e:
            faltan.append(str(e))
            continue
        if not str(x.get('origen_cantidad') or '').strip():
            faltan.append(f'origen_cantidad de {i} (plano, medida en sitio, dicho por el cliente o supuesto)')
            continue
        (motor if i in APU else refs).append((item, cant, x['origen_cantidad']))
    if not (motor or refs) and not faltan:
        faltan.append('partidas')
    if faltan:
        return 'NO SE CALCULÓ. Pregunta al arquitecto, sin inventar:\n- ' + '\n- '.join(faltan), 2

    out = [f"# PRELIMINAR {p['proyecto']} (no es cotización final)", p.get('descripcion') or '',
           f'Fecha: {datetime.date.today().isoformat()} · MXN']
    neto, avisos, huella = D(0), [], None
    iva = numero(p['iva_porcentaje'], 'iva') / 100
    if motor:
        proj = proyecto_motor(p, motor)
        proj['budget'] = None  # el presupuesto se compara contra el total completo
        r = run(proj)
        if r['totals'] is None:
            return 'EL MOTOR BLOQUEÓ EL CÁLCULO:\n- ' + '\n- '.join(r['issues']), 2
        t, huella = r['totals'], r['input_sha256']
        out += ['', '## A. Calculado con el motor (APU, costo directo)', '| ID | Cantidad | Unidad | Costo directo | Origen de cantidad |', '|---|---|---|---|---|']
        for (a, cant, origen), linea in zip(motor, r['lines']):
            out.append(f"| {a['id']} | {cant} | {a['unidad']} | {mxn(linea['direct'])} | {origen} |")
            if a['conciliado'] != 'YES':
                avisos.append(f"{a['id']} no concilia con su fuente: revisar la receta")
        out += ['', f"Directo {mxn(t['direct'])} · Indirectos {mxn(t['indirect'])} · Financiamiento {mxn(t['finance'])} · Riesgo {mxn(t['risk'])}",
                f"Costo de producción {mxn(t['production_cost'])} · **Venta sin IVA (recargo 40 %) {mxn(t['sale_net'])}**",
                f"Estado del motor: {r['state']} (provisional)"]
        neto += D(t['sale_net'])
    if refs:
        out += ['', '## B. Referencia histórica de venta (sin motor, sin recargo adicional)', '| ID | Concepto | Cantidad | Unidad | Precio | Importe | Origen de cantidad |', '|---|---|---|---|---|---|---|']
        sub = D(0)
        for c, cant, origen in refs:
            imp = (D(str(c['precio_venta_sin_iva'])) * cant).quantize(D('0.01'), ROUND_HALF_UP)
            sub += imp
            out.append(f"| {c['id']} | {c['descripcion'][:60]} | {cant} | {c['unidad']} | {mxn(c['precio_venta_sin_iva'])} | {mxn(imp)} | {origen} |")
        out.append(f'\nSubtotal B sin IVA: {mxn(sub)}')
        neto += sub
    imp_iva = (neto * iva).quantize(D('0.01'), ROUND_HALF_UP)
    total = neto + imp_iva
    faltantes = [f for f in p.get('faltantes') or [] if str(f.get('concepto') or '').strip()]
    if info is not None:
        info.update(total=total, incompleto=bool(faltantes), partidas={x['id']: str(x['cantidad']) for x in p['partidas']})
    etiqueta = 'TOTAL INCOMPLETO (hay conceptos sin precio)' if faltantes else 'TOTAL PRELIMINAR'
    out += ['', f'## {etiqueta}', f'Sin IVA {mxn(neto)} · IVA {mxn(imp_iva)} · **Con IVA {mxn(total)}**']
    if motor and refs:
        out.append('Mezcla A y B: revisar que ningún concepto esté cobrado dos veces.')
    if p.get('presupuesto_cliente_con_iva') not in (None, ''):
        b = numero(p['presupuesto_cliente_con_iva'], 'presupuesto', True)
        out.append(f'Presupuesto del cliente {mxn(b)} · Diferencia {mxn(total - b)} ({(total - b) / b * 100:.1f} %). El precio no se ajusta para que quepa; proponer cambios de alcance.')
    if faltantes:
        out += ['', '## Sin precio (unknown)'] + [f"- {f['concepto']}: {f.get('razon') or 'sin dato'}" for f in faltantes]
    out += ['', '## Pendiente antes de usarse con un cliente',
            '- Revisión de un arquitecto de CE.', '- Precios históricos: validar vigencia con proveedores.',
            '- Fletes, instalación en sitio y todo lo no listado: no incluidos.',
            '- Cumplimiento normativo y estructura: sin revisar (no es dictamen).']
    out += ['- ' + a for a in avisos]
    out += ['', f'Huella del pedido: {fingerprint(p)[:16]}' + (f' · motor: {huella[:16]}' if huella else '')]
    return '\n'.join(out), 0


def comparar(base, alt):
    """Compara dos pedidos completos con las mismas reglas comerciales."""
    if not str(alt.get('razon_alternativa') or '').strip():
        return 'NO SE COMPARÓ: la alternativa necesita "razon_alternativa" (qué cambia de alcance y por qué).', 2
    for k in ('indirectos_porcentaje', 'iva_porcentaje', 'presupuesto_cliente_con_iva'):
        if str(base.get(k)) != str(alt.get(k)):
            return f'NO SE COMPARÓ: "{k}" cambió. Se compara alcance con las mismas reglas.', 2
    a, b = {}, {}
    for nombre, p, info in (('base', base, a), ('alternativa', alt, b)):
        texto, cod = calcular(p, info)
        if cod:
            return f'{nombre}: {texto}', cod
    ids = sorted(set(a['partidas']) | set(b['partidas']))
    out = ['# Comparación de alternativas (preliminar)', alt['razon_alternativa'], '',
           '| ID | Base | Alternativa |', '|---|---|---|']
    out += [f"| {i} | {a['partidas'].get(i, '—')} | {b['partidas'].get(i, '—')} |" for i in ids
            if a['partidas'].get(i) != b['partidas'].get(i)]
    out += ['', f"Base con IVA {mxn(a['total'])} · Alternativa {mxn(b['total'])} · Diferencia {mxn(a['total'] - b['total'])}"]
    if a['incompleto'] or b['incompleto']:
        out.append('Hay conceptos sin precio: la diferencia está INCOMPLETA y no es un ahorro confirmado.')
    out.append('Quitar alcance requiere aceptación del cliente y revisión de arquitecto. El recargo no se reduce.')
    return '\n'.join(out), 0


def main(a):
    if len(a) == 3 and a[0] == 'comparar':
        try:
            texto, codigo = comparar(*(json.loads(pathlib.Path(x).read_text(encoding='utf-8')) for x in a[1:]))
        except (OSError, ValueError, KeyError, TypeError) as e:
            texto, codigo = f'ERROR en el pedido: {e}', 2
        print(texto); return codigo
    if len(a) == 2 and a[0] == 'buscar':
        buscar(a[1]); return 0
    if len(a) == 2 and a[0] == 'plantilla':
        pathlib.Path(a[1]).write_text(json.dumps(PLANTILLA, ensure_ascii=False, indent=2), encoding='utf-8')
        print('Plantilla creada:', a[1]); return 0
    if len(a) == 2 and a[0] == 'calcular':
        try:
            texto, codigo = calcular(json.loads(pathlib.Path(a[1]).read_text(encoding='utf-8')))
        except (OSError, ValueError, KeyError, TypeError) as e:
            texto, codigo = f'ERROR en el pedido: {e}', 2
        print(texto); return codigo
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
