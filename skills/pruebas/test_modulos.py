import copy, importlib.util, json, pathlib, re, subprocess, sys, tempfile, unittest, zipfile
S = pathlib.Path(__file__).resolve().parents[1]
REPO = S.parent
sys.dont_write_bytecode = True


def mod(ruta):
    spec = importlib.util.spec_from_file_location(pathlib.Path(ruta).stem, S / ruta)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def plantilla(ruta):
    return json.loads((S / ruta).read_text(encoding='utf-8'))


class Modulos(unittest.TestCase):
    def test_areas(self):
        m = mod('programa-anteproyecto/scripts/areas.py'); p = plantilla('programa-anteproyecto/plantillas/programa.json')
        self.assertEqual(m.calcular(p)[1], 2)
        p.update(area_disponible_m2=5, circulacion_porcentaje=20); p['espacios'][0].update(largo_m=2, ancho_m=3)
        t, c = m.calcular(p); self.assertEqual(c, 0); self.assertIn('7.20 m²', t); self.assertIn('FALTAN 2.20', t)

    def test_aberturas(self):
        m = mod('contenedores/scripts/aberturas.py'); p = plantilla('contenedores/plantillas/aberturas.json')
        self.assertEqual(m.calcular(p)[1], 2)
        p['aberturas'][0].update(ancho_m=2, alto_m=1, caso='A')
        t, c = m.calcular(p); self.assertEqual(c, 0); self.assertIn('6.00 ml', t); self.assertIn('sin base técnica', t); self.assertIn('REVISIÓN ESTRUCTURAL', t)
        p['aberturas'][0]['ancho_m'] = 20; self.assertEqual(m.calcular(p)[1], 2)

    def test_normativa(self):
        m = mod('revision-normativa/scripts/normativa.py')
        t, c = m.revisar('Toluca', 'México', ['food_service']); self.assertEqual(c, 0); self.assertIn('NOM-251', t); self.assertIn('LOCAL-CONSTRUCTION-PC', t)
        self.assertEqual(m.revisar(None, None, ['inventada'])[1], 2)

    def test_generadores(self):
        m = mod('cuantificacion/scripts/generadores.py'); p = plantilla('cuantificacion/plantillas/generadores.json')
        self.assertEqual(m.calcular(p)[1], 2)
        p['renglones'][0]['generador'].update(length=6, width=2.4, height=2.4, openings=3)
        t, c = m.calcular(p); self.assertEqual(c, 0); self.assertIn('37.320', t)

    def test_comparativo(self):
        m = mod('materiales-compras/scripts/comparativo.py'); o = plantilla('materiales-compras/plantillas/comparativo.json')['opciones'][0]
        self.assertEqual(m.calcular({'opciones': [o]})[1], 2)
        o.update(precio=696, fecha='2026-12-04', fuente='ejemplo sintético')
        t, c = m.calcular({'opciones': [o]}); self.assertEqual(c, 0); self.assertIn('| 100.00 | unknown |', t); self.assertIn('NO es concluyente', t)

    def test_cargas(self):
        m = mod('instalaciones/scripts/cargas.py'); p = plantilla('instalaciones/plantillas/equipos.json')
        self.assertEqual(m.calcular(p)[1], 2)
        p['equipment'][0].update(kw=2, hours_per_day=8, duty_cycle=0.5, simultaneity=1)
        t, c = m.calcular(p); self.assertEqual(c, 0); self.assertIn('Conectada 2 kW', t)

    def test_cronograma(self):
        m = mod('obra-planeacion/scripts/cronograma.py'); p = plantilla('obra-planeacion/plantillas/plan.json')
        p['tareas'].append({'id': 'T3', 'nombre': 'x', 'dias': 1, 'depende': ['T1']})
        t, c = m.calcular(p); self.assertEqual(c, 0); self.assertIn('Duración: 8 días', t); self.assertIn('Termina 2027-01-13', t); self.assertIn('| 4 |', t)
        p['tareas'][0]['depende'] = ['T2']; self.assertIn('círculo', m.calcular(p)[0])

    def test_comparar_alternativas(self):
        m = mod('cotizador-ce/scripts/cotizar.py')
        b = {"proyecto": "T", "indirectos_porcentaje": 10, "financiamiento_mxn": 0, "riesgo_mxn": 0, "iva_porcentaje": 16,
             "partidas": [{"id": "APU-001", "cantidad": 10, "origen_cantidad": "x"}], "faltantes": []}
        a = copy.deepcopy(b); a['partidas'][0]['cantidad'] = 5
        self.assertEqual(m.comparar(b, a)[1], 2)
        a['razon_alternativa'] = 'menos corte'; t, c = m.comparar(b, a); self.assertEqual(c, 0); self.assertIn('Diferencia', t)
        a['indirectos_porcentaje'] = 0; self.assertEqual(m.comparar(b, a)[1], 2)

    def test_zips_autonomos_y_al_dia(self):
        """Cada ZIP se descomprime fuera del repo, importa y ejecuta sus scripts."""
        nombres = sorted(p.parent.name for p in S.glob('*/SKILL.md'))
        self.assertEqual(nombres, sorted(p.stem for p in (S / 'zips').glob('*.zip')))
        for n in nombres:
            with tempfile.TemporaryDirectory() as d:
                zipfile.ZipFile(S / 'zips' / f'{n}.zip').extractall(d)
                sk = pathlib.Path(d, n)
                self.assertEqual((sk / 'SKILL.md').read_bytes(), (S / n / 'SKILL.md').read_bytes(), n)
                desc = re.search(r'^description: (.*)$', (sk / 'SKILL.md').read_text(), re.M).group(1)
                self.assertLessEqual(len(desc), 200, n)
                self.assertNotIn(': ', desc, n)  # sin comillas, rompería el encabezado YAML
                for f in (S / n).rglob('*.py'):
                    self.assertEqual((sk / f.relative_to(S / n)).read_bytes(), f.read_bytes(), f)
                for script in ('cotizar', 'areas', 'aberturas', 'normativa', 'generadores', 'comparativo', 'cargas', 'cronograma', 'memoria'):
                    ruta = sk / 'scripts' / f'{script}.py'
                    if ruta.exists():
                        r = subprocess.run([sys.executable, '-B', '-c', f'import sys;sys.path.insert(0,{str(ruta.parent)!r});import {script}'], cwd=d, capture_output=True, text=True)
                        self.assertEqual(r.returncode, 0, n + r.stderr)

    def test_enlaces_obsidian(self):
        notas = {p.relative_to(REPO).as_posix()[:-3]: p for p in REPO.rglob('*.md')}
        porn = {p.stem for p in notas.values()}
        revisar = [REPO / 'INICIO.md', REPO / 'memoria' / 'README.md', S / 'Índice de skills CE.md', S / 'README.md', *(S / 'fichas').glob('*.md')]
        rotos = [(f.name, x) for f in revisar for x in re.findall(r'\[\[([^\]|#]+)', f.read_text(encoding='utf-8')) if x not in notas and x not in porn]
        self.assertEqual(rotos, [])


if __name__ == '__main__':
    unittest.main()
