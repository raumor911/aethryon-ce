"""Pruebas de propagacion_montecarlo.py. Datos SINTÉTICOS: no corresponden a ningún cliente ni señal real."""
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import propagacion_montecarlo as pm  # noqa: E402

SCRIPT = str(HERE / "propagacion_montecarlo.py")


def obs(v, tipo="O"):
    return {"estado": "observed", "valor": v, "tipo": tipo}


UNK = {"estado": "unknown"}


def sas_block(sqs=(2, 2, 1, 2, 2, 1), nivel=3, mom=(1, 2, 2, 2, 3), nox=(2, 2, 2, 2, 2), t=2.0):
    return {"sqs": {k: obs(v) for k, v in zip(pm.SQS_COMP, sqs)},
            "oryon_nivel": obs(nivel),
            "momentum": {k: obs(v) for k, v in zip(("D", "I", "P", "C", "R"), mom)},
            "nox": {k: obs(v) for k, v in zip(pm.NOX_COMP, nox)},
            "T": obs(t)}


def all_unknown_sas():
    return {"sqs": {k: UNK for k in pm.SQS_COMP}, "oryon_nivel": UNK,
            "momentum": {k: UNK for k in "DIPCR"}, "nox": {k: UNK for k in pm.NOX_COMP}, "T": UNK}


class Nucleo(unittest.TestCase):
    def test_ejemplos_doc02(self):
        # doc 02: SQS=10, AVI=5, Momentum Real=2, NOX=1, T=2 -> Momentum Confiable=1, SAS=15
        self.assertAlmostEqual(pm.sas_puntual(10, 3, 9, 10, 2.0), 15.0)
        # NOX=0 -> SAS=20
        self.assertAlmostEqual(pm.sas_puntual(10, 3, 9, 0, 2.0), 20.0)
        # SQS=0 -> SAS=0
        self.assertEqual(pm.sas_puntual(0, 3, 9, 0, 2.0), 0.0)

    def test_bandas_doc02(self):
        self.assertEqual(pm.banda(3.05), "monitorear")
        self.assertEqual(pm.banda(13), "priorizar")
        self.assertEqual(pm.banda(3.0), "observar")
        self.assertEqual(pm.banda(0), "observar")
        self.assertEqual(pm.banda(13.000001), "prioridad crítica")
        self.assertEqual(pm.banda(20), "prioridad crítica")

    def test_momentum_real(self):
        esperado = {9: 2, 7: 2, 6: 1, 3: 1, 2: 0, 0: 0, -2: 0, -3: -1, -6: -1, -7: -2, -9: -2}
        for m, r in esperado.items():
            self.assertEqual(pm.momentum_real(m), r, m)

    def test_civ(self):
        self.assertAlmostEqual(sum(pm.CIV_PESOS.values()), 1.0)
        self.assertAlmostEqual(pm.civ_f({k: 1.0 for k in pm.CIV_PESOS}), 1.0)
        self.assertAlmostEqual(pm.civ_a(1.0), 0.0)     # CIV*=0.20: distancia máxima
        self.assertAlmostEqual(pm.civ_a(0.20), 100.0)  # en el objetivo


class Propagacion(unittest.TestCase):
    def test_degenerada_reproduce_ejemplo(self):
        r = pm.correr({"sas": sas_block()}, 2000, 1, escala_err=0.0)["sas"]
        self.assertAlmostEqual(r["sas_central"], 15.0)
        self.assertAlmostEqual(r["mc"]["p5"], 15.0)
        self.assertAlmostEqual(r["mc"]["p95"], 15.0)
        self.assertAlmostEqual(r["mc"]["bandas"]["prioridad crítica"], 1.0, places=9)  # 15 > 13
        r2 = pm.correr({"sas": sas_block(nox=(0, 0, 0, 0, 0))}, 2000, 1, escala_err=0.0)["sas"]
        self.assertAlmostEqual(r2["mc"]["p50"], 20.0)

    def test_nula_exacta_suma_uno_y_coincide_con_mc(self):
        pares = pm.dist_nula_exacta()
        self.assertAlmostEqual(sum(p for _, p, _ in pares), 1.0, places=9)
        ex = pm.resumen_pares(pares)
        mc = pm.correr({"sas": all_unknown_sas()}, 200000, 7)["sas"]["mc"]
        for b in pm.BANDAS:
            self.assertAlmostEqual(mc["bandas"][b], ex["bandas"][b], delta=0.01, msg=b)
        self.assertAlmostEqual(mc["p50"], ex["p50"], delta=0.15)
        self.assertAlmostEqual(mc["p_nox_gt_080"], ex["p_nox_gt_080"], delta=0.005)

    def test_unknown_etiqueta_escenario_y_sin_puntual(self):
        b = sas_block()
        b["T"] = UNK
        r = pm.correr({"sas": b}, 3000, 1)["sas"]
        self.assertEqual(r["etiqueta"], "ESCENARIO")
        self.assertIsNone(r["sas_central"])
        self.assertEqual(r["n_unknown"], 1)

    def test_disputed_no_se_promedia(self):
        b = sas_block(nox=(0, 0, 0, 0, 0))
        b["nox"]["riesgo_narrativo"] = {"estado": "disputed", "alternativas": [0, 2]}
        ent = pm.validar_sas(b)
        cols = pm.simular_sas(ent, 5000, random.Random(3), escala_err=0.0)
        self.assertEqual(set(cols["nox"]), {0.0, 0.2})  # nunca 0.1

    def test_reproducible(self):
        e = {"sas": sas_block(), "civ": {"entradas": {k: UNK for k in pm.CIV_PESOS}}}
        a = json.dumps(pm.correr(e, 3000, 11), sort_keys=True)
        b = json.dumps(pm.correr(e, 3000, 11), sort_keys=True)
        c = json.dumps(pm.correr(e, 3000, 12), sort_keys=True)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_civ_prior_uniforme_centrado(self):
        r = pm.correr({"civ": {"entradas": {k: UNK for k in pm.CIV_PESOS}}}, 50000, 5)["civ"]
        self.assertAlmostEqual(r["civ"]["p50"], 0.5, delta=0.02)
        self.assertEqual(r["etiqueta"], "ESCENARIO")
        self.assertIsNone(r["civ_central"])

    def test_tyche_degenerada(self):
        dims = {k: obs(70.0) for k in pm.TYCHE_DIMS}
        nox = {k: obs(1) for k in pm.NOX_V_COMP}
        r = pm.correr({"tyche": {"dimensiones": dims, "nox_v": nox, "E": obs(60.0)}}, 2000, 1, escala_err=0.0)["tyche"]
        self.assertAlmostEqual(r["tei"]["p50"], 70.0, places=6)      # media geométrica ponderada de valores iguales
        self.assertAlmostEqual(r["npe"]["p50"], 70.0 * 0.5, places=6)
        self.assertEqual(r["p_pasa_compuertas"], 1.0)
        dims2 = {k: obs(100.0) for k in pm.TYCHE_DIMS}
        dims2["AR"] = obs(54.0)                                       # falla la compuerta AR (<55): techo 64
        r2 = pm.correr({"tyche": {"dimensiones": dims2, "nox_v": nox, "E": obs(60.0)}}, 2000, 1, escala_err=0.0)["tyche"]
        self.assertAlmostEqual(r2["tei"]["p50"], 64.0, places=6)
        self.assertEqual(r2["p_pasa_compuertas"], 0.0)


class Validacion(unittest.TestCase):
    def assertRaisesMsg(self, bloque, texto):
        with self.assertRaises(ValueError) as cm:
            pm.correr(bloque, 1000, 1)
        self.assertIn(texto, str(cm.exception))

    def test_entrada_vacia(self):
        self.assertRaisesMsg({}, "no tiene bloques")

    def test_falta_bloque_o_insumo(self):
        b = sas_block()
        del b["nox"]
        self.assertRaisesMsg({"sas": b}, "falta el bloque 'nox'")
        b = sas_block()
        del b["sqs"]["vigencia"]
        self.assertRaisesMsg({"sas": b}, "falta 'vigencia'")

    def test_fuera_de_dominio(self):
        b = sas_block()
        b["sqs"]["vigencia"] = obs(2)  # dominio 0-1
        self.assertRaisesMsg({"sas": b}, "fuera de dominio")

    def test_not_applicable_se_detiene(self):
        b = sas_block()
        b["nox"]["transparencia_contractual"] = {"estado": "not_applicable"}
        self.assertRaisesMsg({"sas": b}, "not_applicable")

    def test_estimated_sin_metodo(self):
        b = sas_block()
        b["T"] = {"estado": "estimated", "valor": 1.5, "tipo": "I"}
        self.assertRaisesMsg({"sas": b}, "estimated requiere método")

    def test_unknown_con_cero_no_vale(self):
        b = sas_block()
        b["T"] = {"estado": "unknown", "valor": 0}
        self.assertRaisesMsg({"sas": b}, "unknown usa valor null")

    def test_cli_errores(self):
        with tempfile.TemporaryDirectory() as d:
            vacio = Path(d) / "vacio.json"
            vacio.write_text("{}", encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", SCRIPT, "--entrada", str(vacio)], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("Error:", r.stderr)
            r = subprocess.run([sys.executable, "-I", SCRIPT, "--entrada", str(Path(d) / "no_existe.json")], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            roto = Path(d) / "roto.json"
            roto.write_text("{no es json", encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", SCRIPT, "--entrada", str(roto)], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)


def conv(tipo_conv, nicho, estado, id_="", **kw):
    d = {"tipo_convergencia": tipo_conv, "nicho": nicho, "id": id_, "estado": estado}
    d.update(kw)
    return d


class Contexto(unittest.TestCase):
    def test_convergencia_degenerada_y_prior(self):
        b = {"convergencia": {"entradas": [
            conv("comunicacional", "consultorio", "observed", "a", valor=0.8, tipo="O"),
            conv("organizacional", "consultorio", "unknown", "b")]}}
        r = pm.correr(b, 20000, 3, escala_err=0.0)["convergencia"]
        a, u = r["resultados"]
        self.assertAlmostEqual(a["p50"], 0.8, places=9)
        self.assertAlmostEqual(a["p5"], a["p95"], places=9)
        self.assertAlmostEqual(u["p50"], 0.5, delta=0.02)
        self.assertEqual(u["etiqueta"], "ESCENARIO")
        self.assertEqual(r["n_tipos"], 2)

    def test_convergencia_sin_agregado_entre_tipos(self):
        b = {"convergencia": {"entradas": [
            conv("comunicacional", "x", "observed", valor=0.9, tipo="O"),
            conv("de mercados", "x", "observed", valor=0.1, tipo="O")]}}
        r = pm.correr(b, 2000, 1)["convergencia"]
        self.assertNotIn("promedio", json.dumps(r, ensure_ascii=False).replace("no se promedian", ""))
        self.assertEqual(len(r["resultados"]), 2)
        self.assertIn("Sin agregado", r["advertencia"])

    def test_convergencia_disputada_conserva_alternativas(self):
        b = {"convergencia": {"entradas": [conv("de mercados", "x", "disputed", "d", alternativas=[0.4, 0.8])]}}
        r = pm.correr(b, 2000, 1)["convergencia"]["resultados"][0]
        self.assertEqual(r["alternativas"], [0.4, 0.8])
        self.assertIsNone(r["p50"])        # un percentil parecería elegir un lado
        self.assertEqual(r["etiqueta"], "DISPUTADA")
        self.assertIn("alternativas: 0.4 · 0.8", pm.informe({"convergencia": pm.correr(b, 2000, 1)["convergencia"]}, 2000, 1, 1.0))

    def test_convergencia_exige_tipo_y_nicho(self):
        for item in ({"estado": "unknown"}, conv("", "x", "unknown"), conv("comunicacional", " ", "unknown")):
            with self.assertRaises(ValueError) as cm:
                pm.correr({"convergencia": {"entradas": [item]}}, 1000, 1)
            self.assertIn("tipo_convergencia", str(cm.exception))

    def test_convergencia_fuera_de_rango_vacia_y_repetida(self):
        with self.assertRaises(ValueError):
            pm.correr({"convergencia": {"entradas": [conv("a", "b", "observed", valor=1.5, tipo="O")]}}, 1000, 1)
        with self.assertRaises(ValueError):
            pm.correr({"convergencia": {"entradas": []}}, 1000, 1)
        with self.assertRaises(ValueError) as cm:
            pm.correr({"convergencia": {"entradas": [conv("a", "b", "unknown", "1"), conv("A", "B", "unknown", "1")]}}, 1000, 1)
        self.assertIn("repite", str(cm.exception))

    def test_civ_objetivo_propio_exige_contexto(self):
        ent = {k: obs(0.3) for k in pm.CIV_PESOS}
        with self.assertRaises(ValueError) as cm:
            pm.correr({"civ": {"entradas": ent, "civ_objetivo": 0.75}}, 1000, 1)
        self.assertIn("contexto", str(cm.exception))
        with self.assertRaises(ValueError):
            pm.correr({"civ": {"entradas": ent, "contexto": {"canal": "landing", "audiencia": "", "etapa": "decisión"}}}, 1000, 1)
        r = pm.correr({"civ": {"entradas": ent, "civ_objetivo": 0.75,
                               "contexto": {"canal": "landing", "audiencia": "pyme", "etapa": "decisión"}}}, 2000, 1, escala_err=0.0)["civ"]
        self.assertEqual(r["contexto"]["canal"], "landing")
        self.assertAlmostEqual(r["civ_central"], 0.3)
        self.assertAlmostEqual(r["civ_a"]["p50"], pm.civ_a(0.3, 0.75))

    def test_civ_sin_contexto_usa_cistar_editorial(self):
        ent = {k: obs(0.2) for k in pm.CIV_PESOS}
        r = pm.correr({"civ": {"entradas": ent}}, 2000, 1, escala_err=0.0)["civ"]
        self.assertIsNone(r["contexto"])
        self.assertAlmostEqual(r["civ_a"]["p50"], 100.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
