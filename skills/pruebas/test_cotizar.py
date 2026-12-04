import copy, sys, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'cotizador-ce' / 'scripts'))
import cotizar as c

BASE = {"proyecto": "T", "descripcion": "prueba", "indirectos_porcentaje": 10, "financiamiento_mxn": 0,
        "riesgo_mxn": 0, "iva_porcentaje": 16, "faltantes": [],
        "partidas": [{"id": "APU-001", "cantidad": 10, "origen_cantidad": "supuesto"}]}


class Cotizar(unittest.TestCase):
    def test_motor_aplica_40_sobre_costo_completo(self):
        texto, cod = c.calcular(BASE)
        self.assertEqual(cod, 0, texto)
        directo = round(c.APU['APU-001']['directo'] * 10, 2)   # 2670.16
        venta = round(round(directo * 1.10, 2) * 1.40, 2)
        self.assertIn(f'${venta:,.2f}', texto)
        self.assertIn(f'${venta + round(venta * .16, 2):,.2f}', texto)

    def test_dato_faltante_no_calcula(self):
        for k in ('indirectos_porcentaje', 'riesgo_mxn', 'iva_porcentaje', 'financiamiento_mxn'):
            p = copy.deepcopy(BASE); p[k] = None
            texto, cod = c.calcular(p)
            self.assertEqual(cod, 2); self.assertIn(k, texto); self.assertNotIn('TOTAL', texto)

    def test_id_inventado_cantidad_y_repetido(self):
        for partidas in ([{"id": "APU-999", "cantidad": 1, "origen_cantidad": "x"}],
                         [{"id": "APU-001", "cantidad": 0, "origen_cantidad": "x"}],
                         [{"id": "APU-001", "cantidad": 1, "origen_cantidad": ""}],
                         BASE['partidas'] * 2, []):
            p = copy.deepcopy(BASE); p['partidas'] = partidas
            self.assertEqual(c.calcular(p)[1], 2)

    def test_referencia_sin_recargo_y_faltante_marca_incompleto(self):
        p = copy.deepcopy(BASE)
        p['partidas'] = [{"id": "CE-0001", "cantidad": 2, "origen_cantidad": "plano"}]
        p['faltantes'] = [{"concepto": "grúa", "razon": "sin precio"}]
        texto, cod = c.calcular(p)
        self.assertEqual(cod, 0); self.assertIn('$517.34', texto); self.assertIn('TOTAL INCOMPLETO', texto)

    def test_todos_los_apu_calculan(self):
        for i in c.APU:
            p = copy.deepcopy(BASE); p['partidas'] = [{"id": i, "cantidad": 3, "origen_cantidad": "x"}]
            texto, cod = c.calcular(p)
            self.assertEqual(cod, 0, i + ' ' + texto)

    def test_presupuesto_no_ajusta_precio(self):
        p = copy.deepcopy(BASE); p['presupuesto_cliente_con_iva'] = 100
        self.assertIn('no se ajusta', c.calcular(p)[0])


if __name__ == '__main__':
    unittest.main()
