import json, os, tempfile, unittest, io, contextlib
import telemetria_uso as T

def u(i, c, r, o): return {"input_tokens": i, "cache_creation_input_tokens": c, "cache_read_input_tokens": r, "output_tokens": o}
def asst(rid, usage, **kw): return {"type": "assistant", "requestId": rid, "sessionId": "S", "timestamp": "t", "message": {"model": "m", "usage": usage, "content": kw.pop("content", [])}, **kw}
def user(pid): return {"type": "user", "promptId": pid}

def escribir(lineas):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8")
    for l in lineas: f.write((l if isinstance(l, str) else json.dumps(l)) + "\n")
    f.close(); return f.name

class P(unittest.TestCase):
    def test_deduplica_por_solicitud_y_conoce_la_ultima(self):
        r = escribir([user("p1"), asst("r1", u(1, 10, 100, 5)), asst("r1", u(1, 10, 100, 5)), asst("r2", u(2, 0, 50, 7))])
        turnos, _, n, s = T.leer(r)
        self.assertEqual((n, s), (3, 2)); t = turnos[0]
        self.assertEqual((t["input_tokens"], t["cache_creation_input_tokens"], t["cache_read_input_tokens"], t["output_tokens"]), (3, 10, 150, 12))
    def test_dos_turnos(self):
        r = escribir([user("a"), asst("r1", u(1, 0, 0, 1)), user("b"), asst("r2", u(2, 0, 0, 2))])
        turnos, *_ = T.leer(r); self.assertEqual([t["turno"] for t in turnos], ["a", "b"])
    def test_usage_incompleto_falla_visible(self):
        r = escribir([user("a"), asst("r1", {"input_tokens": 1})])
        with self.assertRaises(T.FormatoInesperado): T.leer(r)
    def test_sin_requestid_falla_visible(self):
        o = asst("r1", u(1, 0, 0, 1)); del o["requestId"]
        with self.assertRaises(T.FormatoInesperado): T.leer(escribir([user("a"), o]))
    def test_archivo_vacio_y_lineas_corruptas(self):
        turnos, res, n, s = T.leer(escribir(["", "no es json", user("a")])); self.assertEqual((turnos, n, s), ([], 0, 0))
    def test_asistente_antes_de_cualquier_prompt(self):
        turnos, *_ = T.leer(escribir([asst("r1", u(1, 0, 0, 1))])); self.assertEqual(turnos[0]["turno"], "sin-turno")
    def test_sin_contenido_en_la_salida(self):
        sec = "TEXTO-SECRETO-DE-CLIENTE"
        c = [{"type": "text", "text": sec}, {"type": "tool_use", "input": {"file_path": "/V/Expedientes/x.md"}}]
        r = escribir([user("a"), asst("r1", u(1, 0, 0, 1), content=c)])
        turnos, *_ = T.leer(r, "/V"); out = tempfile.mktemp(suffix=".csv"); T.escribir_csv(turnos, out)
        txt = open(out, encoding="utf-8").read()
        self.assertNotIn(sec, txt); self.assertIn("Expedientes", txt); self.assertNotIn("x.md", txt)
    def test_reproducible(self):
        r = escribir([user("a"), asst("r1", u(1, 2, 3, 4))])
        self.assertEqual(T.totales(T.leer(r)[0]), T.totales(T.leer(r)[0]))

class H(unittest.TestCase):
    def test_upsert_idempotente(self):
        r = escribir([user("a"), asst("r1", u(1, 0, 0, 1))]); d = tempfile.mktemp(suffix=".csv")
        T.upsert_csv(T.leer(r)[0], d); T.upsert_csv(T.leer(r)[0], d)
        with open(d, encoding="utf-8") as f: self.assertEqual(len(f.read().strip().splitlines()), 2)
    def test_upsert_actualiza_turno_incompleto(self):
        d = tempfile.mktemp(suffix=".csv")
        T.upsert_csv(T.leer(escribir([user("a"), asst("r1", u(1, 0, 0, 1))]))[0], d)
        T.upsert_csv(T.leer(escribir([user("a"), asst("r1", u(1, 0, 0, 1)), asst("r2", u(1, 0, 0, 4))]))[0], d)
        with open(d, encoding="utf-8") as f: filas = f.read().strip().splitlines()
        self.assertEqual(len(filas), 2); self.assertTrue(filas[1].endswith(",2,0,0,5"))
    def test_hook_no_falla_ni_bloquea(self):
        bit = tempfile.mktemp(suffix=".log")
        self.assertEqual(T.hook("no json", tempfile.mktemp(), "", bit), 0)
        self.assertEqual(T.hook(json.dumps({"transcript_path": "/no/existe"}), tempfile.mktemp(), "", bit), 0)
        self.assertEqual(len(open(bit, encoding="utf-8").read().splitlines()), 2)
    def test_hook_escribe_fila(self):
        r = escribir([user("a"), asst("r1", u(1, 2, 3, 4))]); d = tempfile.mktemp(suffix=".csv")
        self.assertEqual(T.hook(json.dumps({"transcript_path": r}), d, "", tempfile.mktemp()), 0)
        self.assertTrue(os.path.exists(d))

if __name__ == "__main__": unittest.main()
