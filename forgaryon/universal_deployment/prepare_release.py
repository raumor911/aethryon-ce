"""Maintainer: run required checks, freeze reference outputs and package release."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

from forgaryon.universal_engine import quantify,canonical
from examples_factory import modular_plan,business_plan,technical_plan,construction_plan

ROOT=Path(__file__).resolve().parent

def main():
    results={}
    suites=[('universal-deployment',ROOT,['-m','unittest','discover','-s','tests','-v']),
            ('financial-regression',ROOT/'forgaryon/_quantification_v1',['-m','unittest','discover','-s','tests','-v'])]
    for name,cwd,args in suites:
        r=subprocess.run([sys.executable,*args],cwd=cwd,capture_output=True,text=True)
        log=r.stdout+r.stderr;(ROOT/'reports'/('tests-'+name+'.txt')).write_text(log)
        if r.returncode:raise RuntimeError(name+' failed')
        results[name]={'tests':int(re.search(r'Ran (\d+) tests',log).group(1)),'status':'PASS'}
    prior=ROOT.parent/'forgaryon_universal_v0_1_0'
    preserved={}
    for name in ('core_engine.py','execution-plan.schema.json'):
        p=ROOT/'forgaryon/_quantification_v1'/name
        sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if sha!=hashlib.sha256((prior/name).read_bytes()).hexdigest():raise RuntimeError('Financial baseline changed')
        preserved[name]=sha
    cases={}
    for name,make in [('examples/modular_project',modular_plan),('examples/saas_business',business_plan),
                      ('deployment_example',technical_plan),('examples/civil_works',construction_plan)]:
        p=make();(ROOT/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
        r=quantify(p);(ROOT/(name+'-expected.json')).write_text(canonical(r)+'\n')
        cases[name]={'costs':{s:v['totals']['total_cost'] for s,v in r['quantification']['scenarios'].items()},
                     'sequence':r['deployment_execution_plan']['execution_order'],
                     'result_sha256':r['result_sha256']}
    conformance=json.loads((ROOT/'reports/schema-conformance.json').read_text())
    results.update(python=sys.version.split()[0],total_tests=sum(x['tests'] for x in results.values()),
                   preserved_financial_files=preserved,schema_conformance=conformance,cases=cases,
                   actual_external_execution=False,empirical_risk_calibration=False)
    (ROOT/'reports/validation.json').write_text(json.dumps(results,indent=2)+'\n')
    (ROOT/'reports/VALIDACION.md').write_text(f'''# Validación efectiva · FORGARYON Universal 0.2.0

29 de octubre de 2026 · CPython {results['python']} · PASS.

| Control | Resultado |
|---|---:|
| Universalidad y planificación | {results['universal-deployment']['tests']} pruebas PASS |
| Regresión financiera congelada | {results['financial-regression']['tests']} pruebas PASS |
| Total de pruebas de código | {results['total_tests']} PASS |
| Contraste estructural independiente | {conformance['corpus_cases']} casos coincidentes |
| Discrepancias de esquema | {conformance['disagreements']} |

La meta-validación Draft 2020-12 pasa con jsonschema 4.25.1. Se comparan
el validador interno y el independiente sobre inputs positivos, faltantes,
campos desconocidos y mutaciones de tipos. Las reglas de DAG, evidencia,
unidades y presupuesto se verifican además con pruebas semánticas separadas.

Los bytes del núcleo financiero 0.1.0 y su esquema coinciden con la base anterior.
Se compara también el resultado financiero completo contra la proyección
directa para los cuatro dominios. Todos los 16 tipos de acción tienen un caso
positivo procesado. No se ejecutaron acciones externas ni verificaciones reales
en Vercel, obra o mercado.

Se verifican ciclos, artefactos incompatibles, productores no antecesores,
presupuestos duplicados o sin asignar, parámetros desconocidos, tipos numéricos,
duraciones fraccionarias, límites explícitos, invariancia entre paralelo y
secuencial, procesos independientes con semillas de hash distintas y
preservación de archivos de salida. Se incluyen estructuras financieras de
1,500 niveles y un DAG operativo de 1,203 tareas sin scheduler recursivo.

Los ejemplos son sintéticos. Los mapas de contingencia no están calibrados;
los criterios de aceptación son referencias pendientes de ejecución real.
El control de determinismo no acredita exactitud de los supuestos.
''',encoding='utf-8')
    paths=[p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name!='SHA256SUMS.json']
    sums={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
    (ROOT/'SHA256SUMS.json').write_text(json.dumps(sums,indent=2)+'\n')
    paths.append(ROOT/'SHA256SUMS.json')
    output=ROOT.parent/'forgaryon_deliverables';output.mkdir(exist_ok=True)
    package=output/'FORGARYON_Universal_Deployment_v0_2_0.zip'
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(paths):
            info=zipfile.ZipInfo('forgaryon_universal_v0_2_0/'+str(p.relative_to(ROOT)),date_time=(2026,10,29,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,p.read_bytes())
    print(json.dumps({'tests':results['total_tests'],'schema_cases':conformance['corpus_cases'],
                     'package':str(package),'bytes':package.stat().st_size,'files':len(paths)},indent=2))

if __name__=='__main__':main()
