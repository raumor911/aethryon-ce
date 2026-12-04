"""Regenera skills/zips/. Uso: python3 skills/construir.py"""
import pathlib, zipfile
R = pathlib.Path(__file__).resolve().parent
M = R.parent / 'forgaryon' / 'motor' / 'FORGARYON_Claude_v2_3_1'
MOTOR = {
    'cotizador-ce': ['engine.py', 'commercial.py', 'budget.py', 'compliance.py', 'regulatory_rules.json'],
    'revision-normativa': ['compliance.py', 'regulatory_rules.json'],
    'cuantificacion': ['engine.py'],
    'instalaciones': ['engine.py', 'math_tools.py'],
}
# Archivos compartidos entre módulos: destino dentro del ZIP -> origen único en el repositorio.
CAD = {'scripts/geometria.py': R / 'compartido' / 'geometria.py', 'scripts/medidas.py': R / 'compartido' / 'medidas.py',
       'datos/contenedores.json': R / 'contenedores' / 'datos' / 'contenedores.json'}
EXTRA = {'autocad-ce': CAD, 'sketchup-ce': CAD}
(R / 'zips').mkdir(exist_ok=True)
for carpeta in sorted(p.parent for p in R.glob('*/SKILL.md')):
    nombre = carpeta.name
    archivos = {f.relative_to(R).as_posix(): f for f in carpeta.rglob('*')
                if f.is_file() and '__pycache__' not in f.parts and f.name != '.DS_Store'}
    archivos.update({f'{nombre}/scripts/{x}': M / x for x in MOTOR.get(nombre, [])})
    archivos.update({f'{nombre}/{d}': f for d, f in EXTRA.get(nombre, {}).items()})
    with zipfile.ZipFile(R / 'zips' / f'{nombre}.zip', 'w') as z:
        for destino, f in sorted(archivos.items()):
            info = zipfile.ZipInfo(destino, (2026, 12, 4, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, f.read_bytes())
    print(nombre, len(archivos))
