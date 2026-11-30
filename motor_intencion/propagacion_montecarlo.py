#!/usr/bin/env python3
"""Propagación Monte Carlo de SAS, CIV y tríada TYCHE con priors para insumos desconocidos (v0.1, en sombra).

Uso:
    python3 propagacion_montecarlo.py --entrada senal.json [--sims 20000] [--semilla 20261114] [--json] [--sin-error]

Contrato
  Entrada : JSON con bloques opcionales "sas", "civ", "tyche" y "convergencia". Cada insumo es
            {"estado": observed|estimated|unknown|disputed, "valor": x, "tipo": O|I|R, "metodo": "...", "alternativas": [...]}
  Salida  : distribución (p5, p50, p95) de SAS, CIV/CIV_A y TEI/NPE/CARS; probabilidad de cada banda y de cada
            compuerta; línea base de ignorancia total del SAS (exacta); sensibilidad.
  Reglas  : un insumo `unknown` no se rellena con un valor: se simula con un prior uniforme sobre su dominio
            (máxima entropía). Un insumo `disputed` se simula eligiendo entre sus alternativas, sin promediar.
            El registro conserva `unknown`; solo el cálculo usa el prior. Con algún `unknown` el resultado se
            etiqueta ESCENARIO y nunca se presenta como SAS puntual (doc 02 §3).
  Casos   : entrada vacía o faltante, valor fuera de dominio, not_applicable (se detiene), estimated sin método,
            unknown con valor distinto de null.
  Acepta  : pruebas de test_propagacion.py (casos del doc 02, bandas, exacto contra Monte Carlo, reproducibilidad).

No cambia fórmulas, pesos, bandas ni compuertas del núcleo. Las constantes marcadas HIPÓTESIS son iniciales y
solo cambian con fila aprobada (calibración v0.4 §7). Solo biblioteca estándar. Sin red. No escribe archivos.
"""
import argparse
import json
import math
import random
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aethryon_autocal import PESOS_TEI, COMPUERTAS, tei as tei_f, cars as cars_f  # noqa: E402

VERSION = "0.1.0"
SEMILLA = 20261114

# HIPÓTESIS (calibración v0.4 §2 y §6): probabilidad de que el codificador difiera un nivel, y desviación por tipo
P_ERR = {"O": 0.10, "I": 0.25, "R": 0.25}
DESV_100 = {"O": 5.0, "I": 15.0, "R": 15.0}   # escala 0-100 (TYCHE)
DESV_01 = {"O": 0.05, "I": 0.15, "R": 0.15}   # escala 0-1 (CIV)

# Dominios del núcleo (doc 02 §2). Se asumen enteros (doc 02: "puntuaciones enteras" en el perfil heredado)
SQS_COMP = {"fuente": [0, 1, 2], "dato_cuantitativo": [0, 1, 2], "vigencia": [0, 1],
            "evidencia_institucional": [0, 1, 2], "convergencia": [0, 1, 2], "transmision": [0, 1]}
ORYON_NIVEL = [1, 2, 3, 4, 5]
AVI = {1: 2, 2: 4, 3: 5, 4: 5, 5: 3}
MOM_COMP = {"D": [-1, 0, 1], "I": [0, 1, 2], "P": [0, 1, 2], "C": [0, 1, 2], "R": [1, 2, 3]}
NOX_COMP = ["disponibilidad", "frecuencia", "auditabilidad", "transparencia_contractual", "riesgo_narrativo"]
NOX_DOM = [0, 1, 2]
T_DOM = [0.5, 1.0, 1.5, 2.0]
CIV_PESOS = {"D_V": 0.25, "P_V": 0.20, "A_V": 0.15, "B_V": 0.15, "F_V": 0.15, "L_V": 0.10}
CIV_STAR = 0.20          # CIV* editorial, decisión de Raúl 2026-11-10
TYCHE_DIMS = list(PESOS_TEI)
NOX_V_COMP = ["nox_disponibilidad", "nox_frecuencia", "nox_auditabilidad", "nox_transparencia", "nox_riesgo_narrativo"]
BANDAS = ["observar", "monitorear", "investigar", "priorizar", "prioridad crítica"]


# ---------- fórmulas del núcleo (doc 02 §2) ----------
def banda(s):
    """Se decide con precisión completa, antes de redondear. [0,3] (3,6] (6,9] (9,13] (13,20]."""
    if s <= 3:
        return BANDAS[0]
    if s <= 6:
        return BANDAS[1]
    if s <= 9:
        return BANDAS[2]
    if s <= 13:
        return BANDAS[3]
    return BANDAS[4]


def momentum_real(m_bruto):
    if m_bruto >= 7:
        return 2
    if m_bruto >= 3:
        return 1
    if m_bruto >= -2:
        return 0
    if m_bruto >= -6:
        return -1
    return -2


def sas_puntual(sqs, nivel, m_bruto, nox_suma, t):
    nox = nox_suma / 10
    mc = momentum_real(m_bruto) * (1 - nox * 0.5)
    return (sqs / 10) * AVI[nivel] * (1 + abs(mc) / 2) * t


def civ_f(x):
    return sum(CIV_PESOS[k] * x[k] for k in CIV_PESOS)


def civ_a(civ, star=CIV_STAR):
    return 100 * (1 - abs(civ - star) / max(star, 1 - star))


# ---------- validación ----------
def _norm(e, nombre, dominio=None, rango=None):
    if not isinstance(e, dict) or "estado" not in e:
        raise ValueError(f"{nombre}: falta el campo 'estado'")
    est = e["estado"]

    def dentro(v):
        if dominio is not None:
            return v in dominio
        return rango[0] <= v <= rango[1]

    if est == "not_applicable":
        raise ValueError(f"{nombre}: not_applicable no se admite en este cálculo; resolver antes (doc 02 §3)")
    if est == "unknown":
        if e.get("valor") is not None:
            raise ValueError(f"{nombre}: unknown usa valor null; un valor 0 o distinto no es desconocido (principio 3)")
        return {"estado": "unknown"}
    if est == "disputed":
        alts = e.get("alternativas")
        if not isinstance(alts, list) or len(alts) < 2:
            raise ValueError(f"{nombre}: disputed requiere al menos dos alternativas")
        for v in alts:
            if not dentro(v):
                raise ValueError(f"{nombre}: alternativa {v} fuera de dominio")
        return {"estado": "disputed", "alternativas": alts}
    if est in ("observed", "estimated"):
        v = e.get("valor")
        if v is None or not dentro(v):
            raise ValueError(f"{nombre}: valor {v!r} ausente o fuera de dominio")
        if e.get("tipo") not in P_ERR:
            raise ValueError(f"{nombre}: tipo debe ser O, I o R")
        if est == "estimated" and not e.get("metodo"):
            raise ValueError(f"{nombre}: estimated requiere método y supuestos (doc 02 §3)")
        return {"estado": est, "valor": v, "tipo": e["tipo"]}
    raise ValueError(f"{nombre}: estado inválido {est!r}")


def validar_sas(b):
    out = {}
    for blq, comps in (("sqs", SQS_COMP), ("momentum", MOM_COMP)):
        if blq not in b:
            raise ValueError(f"sas: falta el bloque '{blq}'")
        for k, dom in comps.items():
            if k not in b[blq]:
                raise ValueError(f"sas.{blq}: falta '{k}'")
            out[(blq, k)] = (_norm(b[blq][k], f"sas.{blq}.{k}", dominio=dom), dom)
    if "nox" not in b:
        raise ValueError("sas: falta el bloque 'nox'")
    for k in NOX_COMP:
        if k not in b["nox"]:
            raise ValueError(f"sas.nox: falta '{k}'")
        out[("nox", k)] = (_norm(b["nox"][k], f"sas.nox.{k}", dominio=NOX_DOM), NOX_DOM)
    for k, dom in (("oryon_nivel", ORYON_NIVEL), ("T", T_DOM)):
        if k not in b:
            raise ValueError(f"sas: falta '{k}'")
        out[("-", k)] = (_norm(b[k], f"sas.{k}", dominio=dom), dom)
    return out


def validar_cont(b, claves, nombre, rango):
    out = {}
    for k in claves:
        if k not in b:
            raise ValueError(f"{nombre}: falta '{k}'")
        out[k] = _norm(b[k], f"{nombre}.{k}", rango=rango)
    return out


# ---------- muestreo ----------
def m_disc(e, dom, rng, escala_err, congelar):
    if e["estado"] == "unknown":
        return dom[len(dom) // 2] if congelar else rng.choice(dom)
    if e["estado"] == "disputed":
        return rng.choice(e["alternativas"])
    v = e["valor"]
    if rng.random() < P_ERR[e["tipo"]] * escala_err:
        i = dom.index(v) + rng.choice([-1, 1])
        v = dom[min(len(dom) - 1, max(0, i))]
    return v


def m_cont(e, lo, hi, desv, rng, escala_err, congelar):
    if e["estado"] == "unknown":
        return (lo + hi) / 2 if congelar else rng.uniform(lo, hi)
    if e["estado"] == "disputed":
        return rng.choice(e["alternativas"])
    sd = desv[e["tipo"]] * escala_err
    x = rng.gauss(e["valor"], sd) if sd > 0 else e["valor"]
    return min(hi, max(lo, x))


# ---------- estadística ----------
def pct(xs, q):
    xs = sorted(xs)
    i = (len(xs) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def varianza(xs):
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


def _rangos(xs):
    orden = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(orden):
        j = i
        while j + 1 < len(orden) and xs[orden[j + 1]] == xs[orden[i]]:
            j += 1
        for k in range(i, j + 1):
            r[orden[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(xs, ys):
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    rx, ry = _rangos(xs), _rangos(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else None


# ---------- SAS ----------
def simular_sas(ent, n, rng, escala_err=1.0, congelar=False):
    cols = {"sas": [], "sqs": [], "avi": [], "mr": [], "nox": [], "t": []}
    for _ in range(n):
        s = {k: m_disc(e, dom, rng, escala_err, congelar) for k, (e, dom) in ent.items()}
        sqs = sum(s[("sqs", k)] for k in SQS_COMP)
        nivel = s[("-", "oryon_nivel")]
        mb = s[("momentum", "D")] * sum(s[("momentum", k)] for k in ("I", "P", "C", "R"))
        nx = sum(s[("nox", k)] for k in NOX_COMP)
        t = s[("-", "T")]
        cols["sas"].append(sas_puntual(sqs, nivel, mb, nx, t))
        cols["sqs"].append(sqs)
        cols["avi"].append(AVI[nivel])
        cols["mr"].append(momentum_real(mb))
        cols["nox"].append(nx / 10)
        cols["t"].append(t)
    return cols


def dist_nula_exacta():
    """Distribución exacta del SAS si todos los insumos son desconocidos con prior uniforme."""
    def conv(conjuntos):
        d = {0: 1.0}
        for c in conjuntos:
            nd = {}
            for a, pa in d.items():
                for b in c:
                    nd[a + b] = nd.get(a + b, 0.0) + pa / len(c)
            d = nd
        return d

    dsqs = conv(list(SQS_COMP.values()))
    dnox = conv([NOX_DOM] * 5)
    davi = {}
    for nv in ORYON_NIVEL:
        davi[nv] = davi.get(nv, 0.0) + 1 / len(ORYON_NIVEL)  # por nivel, el AVI se toma al evaluar
    dmr = {}
    doms = [MOM_COMP[k] for k in ("D", "I", "P", "C", "R")]
    p = 1.0 / math.prod(len(d) for d in doms)
    for D, I, P, C, R in product(*doms):
        k = momentum_real(D * (I + P + C + R))
        dmr[k] = dmr.get(k, 0.0) + p
    pares = []
    for sq, ps in dsqs.items():
        for nv, pa in davi.items():
            for mr, pm in dmr.items():
                for nx, pn in dnox.items():
                    for t in T_DOM:
                        mc = mr * (1 - nx / 10 * 0.5)
                        sas = (sq / 10) * AVI[nv] * (1 + abs(mc) / 2) * t
                        pares.append((sas, ps * pa * pm * pn / len(T_DOM), nx / 10))
    return pares


def resumen_pares(pares):
    pares_o = sorted(pares)
    acum, qs = 0.0, {}
    objetivos = [0.05, 0.50, 0.95]
    for s, p, _ in pares_o:
        acum += p
        for q in objetivos:
            if q not in qs and acum >= q - 1e-12:
                qs[q] = s
    pb = {b: 0.0 for b in BANDAS}
    for s, p, _ in pares:
        pb[banda(s)] += p
    return {"p5": qs[0.05], "p50": qs[0.50], "p95": qs[0.95], "bandas": pb,
            "p_sas_gt_13": sum(p for s, p, _ in pares if s > 13),
            "p_nox_gt_080": sum(p for s, p, nx in pares if nx > 0.80)}


def resumen_mc(cols):
    xs = cols["sas"]
    n = len(xs)
    pb = {b: 0.0 for b in BANDAS}
    for s in xs:
        pb[banda(s)] += 1.0 / n
    return {"p5": pct(xs, 0.05), "p50": pct(xs, 0.5), "p95": pct(xs, 0.95), "bandas": pb,
            "p_sas_gt_13": sum(1 for s in xs if s > 13) / n,
            "p_nox_gt_080": sum(1 for v in cols["nox"] if v > 0.80) / n}


def central_sas(ent):
    """SAS puntual con los valores declarados. None si algún insumo no tiene valor único."""
    s = {}
    for k, (e, _) in ent.items():
        if e["estado"] not in ("observed", "estimated"):
            return None
        s[k] = e["valor"]
    sqs = sum(s[("sqs", k)] for k in SQS_COMP)
    mb = s[("momentum", "D")] * sum(s[("momentum", k)] for k in ("I", "P", "C", "R"))
    nx = sum(s[("nox", k)] for k in NOX_COMP)
    return sas_puntual(sqs, s[("-", "oryon_nivel")], mb, nx, s[("-", "T")])


def bloque_sas(b, n, rng, escala_err):
    ent = validar_sas(b)
    nunk = sum(1 for e, _ in ent.values() if e["estado"] == "unknown")
    ndis = sum(1 for e, _ in ent.values() if e["estado"] == "disputed")
    cols = simular_sas(ent, n, rng, escala_err)
    res = resumen_mc(cols)
    var_t = varianza(cols["sas"])
    cong = simular_sas(ent, n, random.Random(rng.random()), escala_err, congelar=True)
    var_c = varianza(cong["sas"])
    prior_share = None if var_t == 0 else max(0.0, min(1.0, 1 - var_c / var_t))
    sens = {}
    for g in ("sqs", "avi", "mr", "nox", "t"):
        sens[g] = spearman(cols[g], cols["sas"])
    return {"n_insumos": len(ent), "n_unknown": nunk, "n_disputed": ndis,
            "etiqueta": "ESCENARIO" if nunk or ndis else "distribución con error de codificación",
            "sas_central": central_sas(ent), "mc": res,
            "nula_exacta": resumen_pares(dist_nula_exacta()),
            "fraccion_varianza_por_priors_aprox": prior_share, "sensibilidad_spearman": sens}


# ---------- CIV ----------
def _ctx_ok(ctx, claves):
    return isinstance(ctx, dict) and all(isinstance(ctx.get(k), str) and ctx[k].strip() for k in claves)


def bloque_civ(b, n, rng, escala_err):
    ent = validar_cont(b["entradas"], list(CIV_PESOS), "civ.entradas", (0.0, 1.0))
    star = b.get("civ_objetivo", CIV_STAR)
    if not 0.0 < star < 1.0:
        raise ValueError("civ.civ_objetivo debe estar en (0,1)")
    # CIV no es «más es mejor»: se compara contra un objetivo por canal, audiencia y etapa (CI §8.15.9)
    ctx = b.get("contexto")
    if ("civ_objetivo" in b or ctx is not None) and not _ctx_ok(ctx, ("canal", "audiencia", "etapa")):
        raise ValueError("civ: un civ_objetivo propio exige 'contexto' con canal, audiencia y etapa (CI §8.15.9)")
    civs, avs = [], []
    for _ in range(n):
        x = {k: m_cont(e, 0.0, 1.0, DESV_01, rng, escala_err, False) for k, e in ent.items()}
        c = civ_f(x)
        civs.append(c)
        avs.append(civ_a(c, star))
    nunk = sum(1 for e in ent.values() if e["estado"] == "unknown")
    central = None if any(e["estado"] not in ("observed", "estimated") for e in ent.values()) else civ_f({k: e["valor"] for k, e in ent.items()})
    return {"n_unknown": nunk, "civ_objetivo": star, "contexto": ctx, "civ_central": central,
            "civ": {"p5": pct(civs, .05), "p50": pct(civs, .5), "p95": pct(civs, .95)},
            "civ_a": {"p5": pct(avs, .05), "p50": pct(avs, .5), "p95": pct(avs, .95)},
            "etiqueta": "ESCENARIO" if nunk else "distribución con error de codificación"}


# ---------- Convergencia (familia dependiente del contexto) ----------
def bloque_convergencia(b, n, rng, escala_err):
    """Cada convergencia es un juicio 0-1 con su TIPO (comunicacional, organizacional, de mercados, ...) y su NICHO.
    El tipo y el nicho forman parte del nombre del indicador: no se promedian ni se comparan entre tipos."""
    items = b.get("entradas")
    if not isinstance(items, list) or not items:
        raise ValueError("convergencia: 'entradas' debe ser una lista con al menos un elemento")
    salida, vistos = [], set()
    for i, it in enumerate(items):
        nom = f"convergencia.entradas[{i}]"
        if not _ctx_ok(it, ("tipo_convergencia", "nicho")):
            raise ValueError(f"{nom}: requiere 'tipo_convergencia' y 'nicho' (el significado depende del contexto)")
        clave = (it["tipo_convergencia"].strip().lower(), it["nicho"].strip().lower(), it.get("id", ""))
        if clave in vistos:
            raise ValueError(f"{nom}: repite tipo, nicho e id; usa un 'id' distinto")
        vistos.add(clave)
        e = _norm(it, nom, rango=(0.0, 1.0))
        base = {"tipo_convergencia": it["tipo_convergencia"], "nicho": it["nicho"], "id": it.get("id", ""), "estado": e["estado"]}
        if e["estado"] == "disputed":
            # Un percentil de una disputa parecería elegir un lado: se conservan las alternativas, sin resumen (doc 02 §3)
            base.update({"p5": None, "p50": None, "p95": None, "alternativas": e["alternativas"], "etiqueta": "DISPUTADA"})
            salida.append(base)
            continue
        xs = [m_cont(e, 0.0, 1.0, DESV_01, rng, escala_err, False) for _ in range(n)]
        base.update({"p5": pct(xs, .05), "p50": pct(xs, .5), "p95": pct(xs, .95),
                     "etiqueta": "ESCENARIO" if e["estado"] == "unknown" else "distribución con error de codificación"})
        salida.append(base)
    return {"resultados": salida, "n_tipos": len({s["tipo_convergencia"].strip().lower() for s in salida}),
            "advertencia": "Sin agregado entre tipos ni entre nichos: son indicadores distintos (calibración v0.4 §8)."}


# ---------- TYCHE ----------
def bloque_tyche(b, n, rng, escala_err):
    dims = validar_cont(b["dimensiones"], TYCHE_DIMS, "tyche.dimensiones", (1.0, 100.0))
    nox = {k: (_norm(b["nox_v"][k], f"tyche.nox_v.{k}", dominio=NOX_DOM) if k in b.get("nox_v", {}) else _falta("tyche.nox_v." + k)) for k in NOX_V_COMP}
    e_ent = _norm(b["E"], "tyche.E", rango=(1.0, 100.0)) if "E" in b else _falta("tyche.E")
    teis, npes, carss, pasa = [], [], [], 0
    for _ in range(n):
        d = {k: m_cont(e, 1.0, 100.0, DESV_100, rng, escala_err, False) for k, e in dims.items()}
        nx = sum(m_disc(e, NOX_DOM, rng, escala_err, False) for e in nox.values()) / 10
        ev = m_cont(e_ent, 1.0, 100.0, DESV_100, rng, escala_err, False)
        t = tei_f(d)
        teis.append(t)
        npes.append(t * (1 - nx))
        carss.append(cars_f(t, nx, ev))
        if all(d[k] >= u for k, u in COMPUERTAS.items()):
            pasa += 1
    nunk = sum(1 for e in list(dims.values()) + list(nox.values()) + [e_ent] if e["estado"] == "unknown")

    def r(xs):
        return {"p5": pct(xs, .05), "p50": pct(xs, .5), "p95": pct(xs, .95)}
    return {"n_unknown": nunk, "tei": r(teis), "npe": r(npes), "cars": r(carss), "p_pasa_compuertas": pasa / n,
            "etiqueta": "ESCENARIO" if nunk else "distribución con error de codificación"}


def _falta(nombre):
    raise ValueError(f"{nombre}: falta el insumo")


# ---------- informe ----------
def f2(x):
    return "unknown" if x is None else f"{x:.2f}"


def informe(res, n, semilla, escala_err):
    L = [f"# Propagación Monte Carlo · v{VERSION} (sombra)", "",
         f"Simulaciones: {n} · semilla {semilla} · error de codificación {'sí' if escala_err else 'no (prueba)'}.",
         "Los insumos `unknown` usan prior uniforme sobre su dominio; no son datos. Autorrevisión: peso en decisión 0.", ""]
    if "sas" in res:
        s = res["sas"]
        m, z = s["mc"], s["nula_exacta"]
        L += [f"## SAS · {s['etiqueta']}", "",
              f"Insumos: {s['n_insumos']} · unknown: {s['n_unknown']} · disputed: {s['n_disputed']}.",
              f"SAS central con valores declarados: {f2(s['sas_central'])} (unknown si algún insumo no tiene valor único).", "",
              "| | p5 | p50 | p95 | P(SAS>13) | P(NOX>0.80) |", "|---|---|---|---|---|---|",
              f"| Declarado | {m['p5']:.2f} | {m['p50']:.2f} | {m['p95']:.2f} | {m['p_sas_gt_13']:.3f} | {m['p_nox_gt_080']:.3f} |",
              f"| Ignorancia total (exacta) | {z['p5']:.2f} | {z['p50']:.2f} | {z['p95']:.2f} | {z['p_sas_gt_13']:.3f} | {z['p_nox_gt_080']:.3f} |", "",
              "| Banda | Declarado | Ignorancia total |", "|---|---|---|"]
        for bnd in BANDAS:
            L.append(f"| {bnd} | {m['bandas'][bnd]:.3f} | {z['bandas'][bnd]:.3f} |")
        L += ["", f"Fracción de la varianza atribuible a priors (aprox., sin interacciones): {f2(s['fraccion_varianza_por_priors_aprox'])}.",
              "Correlación de rangos con el SAS: " + ", ".join(f"{k} {f2(v)}" for k, v in s["sensibilidad_spearman"].items()) + ".", ""]
    if "civ" in res:
        c = res["civ"]
        ctx = c.get("contexto")
        ctx_txt = "contexto no declarado (CIV* editorial por defecto)" if not ctx else ", ".join(f"{k}: {ctx[k]}" for k in ("canal", "audiencia", "etapa"))
        L += [f"## CIV · {c['etiqueta']}", "", f"unknown: {c['n_unknown']} de 6 · CIV* = {c['civ_objetivo']:.2f} · {ctx_txt} · CIV central: {f2(c['civ_central'])}", "",
              "| | p5 | p50 | p95 |", "|---|---|---|---|",
              f"| CIV (0–1) | {c['civ']['p5']:.3f} | {c['civ']['p50']:.3f} | {c['civ']['p95']:.3f} |",
              f"| CIV_A (0–100) | {c['civ_a']['p5']:.1f} | {c['civ_a']['p50']:.1f} | {c['civ_a']['p95']:.1f} |", ""]
    if "convergencia" in res:
        cv = res["convergencia"]
        L += ["## Convergencia por tipo y nicho", "", cv["advertencia"], "",
              "| Tipo | Nicho | Id | Estado | p5 | p50 | p95 | Etiqueta |", "|---|---|---|---|---|---|---|---|"]
        for s in cv["resultados"]:
            if s["estado"] == "disputed":
                L.append(f"| {s['tipo_convergencia']} | {s['nicho']} | {s['id']} | disputed | alternativas: {' · '.join(str(a) for a in s['alternativas'])} | — | — | {s['etiqueta']} |")
            else:
                L.append(f"| {s['tipo_convergencia']} | {s['nicho']} | {s['id']} | {s['estado']} | {s['p5']:.3f} | {s['p50']:.3f} | {s['p95']:.3f} | {s['etiqueta']} |")
        L.append("")
    if "tyche" in res:
        t = res["tyche"]
        L += [f"## TYCHE · {t['etiqueta']}", "", f"unknown: {t['n_unknown']} de 13 · P(pasa las cinco compuertas) = {t['p_pasa_compuertas']:.3f}", "",
              "| | p5 | p50 | p95 |", "|---|---|---|---|"]
        for k, nom in (("tei", "TEI"), ("npe", "NPE"), ("cars", "CARS")):
            L.append(f"| {nom} | {t[k]['p5']:.1f} | {t[k]['p50']:.1f} | {t[k]['p95']:.1f} |")
        L.append("")
    return "\n".join(L)


def correr(ent_json, n, semilla, escala_err=1.0):
    rng = random.Random(semilla)
    res = {}
    if not any(k in ent_json for k in ("sas", "civ", "tyche", "convergencia")):
        raise ValueError("La entrada no tiene bloques 'sas', 'civ', 'tyche' ni 'convergencia'")
    if "sas" in ent_json:
        res["sas"] = bloque_sas(ent_json["sas"], n, rng, escala_err)
    if "civ" in ent_json:
        res["civ"] = bloque_civ(ent_json["civ"], n, rng, escala_err)
    if "tyche" in ent_json:
        res["tyche"] = bloque_tyche(ent_json["tyche"], n, rng, escala_err)
    if "convergencia" in ent_json:
        res["convergencia"] = bloque_convergencia(ent_json["convergencia"], n, rng, escala_err)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--sims", type=int, default=20000)
    ap.add_argument("--semilla", type=int, default=SEMILLA)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--sin-error", action="store_true", help="solo para pruebas: sin error de codificación en insumos observados")
    a = ap.parse_args()
    if a.sims < 1000:
        sys.exit("--sims debe ser al menos 1000")
    try:
        ent = json.loads(Path(a.entrada).read_text(encoding="utf-8"))
        res = correr(ent, a.sims, a.semilla, 0.0 if a.sin_error else 1.0)
    except (OSError, ValueError) as ex:
        sys.exit(f"Error: {ex}")
    print(json.dumps(res, ensure_ascii=False, indent=2) if a.json else informe(res, a.sims, a.semilla, 0.0 if a.sin_error else 1.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
