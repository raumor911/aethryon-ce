import datetime as dt, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'memoria-ce' / 'scripts'))
import memoria as m

T = dt.datetime(2026, 12, 4, 10, 0, 0)


class Memoria(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def n(self, autor, **kw):
        return m.nueva(self.d, autor, kw.pop('proyecto', 'Cafetería 20'), 'Medidas', ahora=T, **kw)

    def test_no_se_pisan_y_marca_disputa(self):
        a = self.n('omar-pedraza', datos=['largo-m=6.05']); b = self.n('liliana-pena', datos=['largo-m=6.10'])
        c = self.n('omar-pedraza', datos=['ancho-m=2.4'])
        self.assertEqual(len({a, b, c}), 3)
        t = m.consultar(self.d, 'cafeteria')
        self.assertIn('EN DISPUTA', t); self.assertIn('Omar Pedraza = 6.05', t); self.assertIn('Liliana Peña = 6.10', t)

    def test_correccion_cierra_disputa(self):
        self.n('omar-pedraza', datos=['largo-m=6.05']); self.n('liliana-pena', datos=['largo-m=6.10'])
        m.nueva(self.d, 'liliana-pena', 'Cafetería 20', 'Corrección', datos=['largo-m=6.05'], ahora=T + dt.timedelta(1))
        self.assertNotIn('EN DISPUTA', m.consultar(self.d))

    def test_proyectos_distintos_no_disputan(self):
        self.n('omar-pedraza', datos=['largo-m=6']); self.n('liliana-pena', proyecto='Kiosco', datos=['largo-m=2'])
        self.assertNotIn('EN DISPUTA', m.consultar(self.d))

    def test_bloquea_sensibles_y_autor_ajeno(self):
        for txt in ('escribir a x@ejemplo.com', 'tel 55 1234 5678', 'RFC XAXX010101000', 'CLABE 012180001234567895'):
            with self.assertRaises(ValueError, msg=txt):
                self.n('omar-pedraza', detalle=txt)
        with self.assertRaises(ValueError):
            self.n('otra-persona')
        self.n('omar-pedraza', detalle='Total $152,340.50 con IVA, largo 6.05 m', datos=['total=152340.50'])


if __name__ == '__main__':
    unittest.main()
