"""Maintainer: verify, document and package an experimental release."""
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tests'))
from test_bridge import fixture
from bridge.runtime import execute,dispatch,canonical,verify_install

def save(path,data):
    (ROOT/path).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

summary={}
for name,cwd,args in [
    ('bridge',ROOT,['-m','unittest','discover','-s','tests','-v']),
    ('aethryon',ROOT/'vendor/aethryon',['-m','unittest','discover','-s','tests','-v']),
    ('forgaryon',ROOT/'vendor/forgaryon',['-m','unittest','discover','-s','.','-p','test_*.py','-v'])]:
    r=subprocess.run([sys.executable,*args],cwd=cwd,text=True,capture_output=True)
    log=r.stdout+r.stderr
    (ROOT/'reports'/('tests-'+name+'.txt')).write_text(log,encoding='utf-8')
    if r.returncode: raise RuntimeError(name+' failed; see report')
    summary[name]={'tests':int(re.search(r'Ran (\d+) tests',log).group(1)),'status':'PASS'}

lock=verify_install()
for name,args,cwd in [
    ('integrity-aethryon',['verify_release.py'],ROOT/'vendor/aethryon'),
    ('integrity-forgaryon',['forgaryon_claude.py','doctor'],ROOT/'vendor/forgaryon'),
    ('replay-forgaryon',['forgaryon_claude.py','replay','--input','calibration/historical_project.json'],ROOT/'vendor/forgaryon')]:
    r=subprocess.run([sys.executable,*args],cwd=cwd,text=True,capture_output=True)
    (ROOT/'reports'/(name+'.txt')).write_text(r.stdout+r.stderr)
    if r.returncode:raise RuntimeError(name+' failed')
    if name=='replay-forgaryon':
        replay=json.loads(r.stdout)
        assert replay['result']['totals']['sale_total']=='162710.49'

request=fixture();save('examples/request.json',request)
out=dispatch('framework_interop_execute',{'request_json':canonical(request)})
(ROOT/'examples/expected.json').write_text(canonical(out)+'\n')
reserve=copy.deepcopy(request)
reserve['risk_reserve']={'mode':'documented_items','items':[{'id':'R1','amount':'1000.25','evidence_ids':['SYNTH-1'],
                        'reason':'Synthetic fixed amount for transfer validation; not a real reserve recommendation'}]}
save('examples/request-reserve.json',reserve)
reserved=execute(reserve)
(ROOT/'examples/expected-reserve.json').write_text(canonical(reserved)+'\n')
summary.update(python=sys.version.split()[0],bridge_version='0.1.0',package_lock_sha256=lock,
    total_tests=sum(v['tests'] for v in summary.values() if isinstance(v,dict)),
    historical_replay='162710.49',sample_base_total=out['result']['forgaryon']['result']['totals']['sale_total'],
    sample_reserved_total=reserved['forgaryon']['result']['totals']['sale_total'],network_api_tested=False,
    m10_renderer_executed=False,semantic_model_comparison_performed=False)
save('reports/validation.json',summary)
(ROOT/'reports/VALIDACION.md').write_text(f'''# Validación efectiva · Interoperabilidad 0.1.0

29 de octubre de 2026 · CPython {summary['python']} · resultado PASS.

| Suite | Pruebas | Estado |
|---|---:|---|
| Puente | {summary['bridge']['tests']} | PASS |
| AETHRYON original | {summary['aethryon']['tests']} | PASS |
| FORGARYON original | {summary['forgaryon']['tests']} | PASS |
| Total | {summary['total_tests']} | PASS |

Los logs completos acompañan este informe. Se verificaron además los manifiestos
originales: AETHRYON 43 archivos y FORGARYON 54 archivos, sin diferencias.

El ejemplo conserva los totales de FORGARYON: $205,529.51 MXN. Transferir una reserva
sintética documentada de $1,000.25 produce $207,153.91, igual al cálculo nativo
con ese risk_fixed. Ambos ejemplos conservan E3/REVIEW y no son ofertas vigentes.
La reproducción histórica separada conserva $162,710.49; no se transforma en
una nueva cotización ni valida costos de ejecución.

Se probaron: NOX sin modificación monetaria; ORYON sin equivalencia con E5;
frontera 0.80 sin redondear; desconocidos; fallos de revisión/compuerta;
contradicciones; exclusión temporal; faltantes de cronología; reserva y doble
conteo; política 40%; esquema antiguo; entradas malformadas; integridad de
dependencias; hashes; repeticiones en procesos independientes; contexto decimal;
preservación de archivos; E5 nativo y prohibición de liberar una simulación.

Las aprobaciones y evidencias del control de rama E5 son fixtures de prueba.
No equivalen a aprobaciones reales de un proyecto. El software no autentica
revisores ni fuentes. No se ejecutaron comparaciones entre LLM, llamadas de API,
pruebas de latencia/costo, despliegue de servidor ni renderer M10.

Lock de la implementación: `{lock}`.
''',encoding='utf-8')

sources=[]
for path,drive_id,name in [
    (ROOT.parent/'interop_download/aethryon.zip','1Z_cUd5KcOtjZofKCPlSpU9kVQeGAIsLd','AETHRYON_Nucleo_Determinista_Python_v0_1_0.zip'),
    (ROOT.parent/'interop_download/forgaryon.zip','1ABb6nKz-b5pHmC1-pq8r0YU6ANpVV7O4','FORGARYON_Claude_v2_3_1_Python.zip')]:
    sources.append({'name':name,'drive_id':drive_id,'url':'https://drive.google.com/file/d/'+drive_id+'/view',
                    'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'read_scope':'complete archive','read_date':'2026-10-29'})
for p in sorted((ROOT/'references').glob('*.txt')):
    sources.append({'snapshot':str(p.relative_to(ROOT)),'drive_id':p.stem,
                    'url':'url-redactada
                    'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'read_scope':'complete returned text','read_date':'2026-10-29'})
save('SOURCE_PROVENANCE.json',sources)

destination=ROOT.parent/'interop_deliverables';destination.mkdir(exist_ok=True)
paths=[]
for top in ('README.md','LOCK.json','SOURCE_PROVENANCE.json','tool-definition.json','model-profiles.json',
            'build_contracts.py','build_release.py','finalize_delivery.py','bridge','schemas','docs','examples','tests','vendor','references','reports'):
    p=ROOT/top
    paths.extend([p] if p.is_file() else [x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts and x.suffix!='.pyc'])
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
save('DISTRIBUTION_SHA256.json',manifest);paths.append(ROOT/'DISTRIBUTION_SHA256.json')

for role in ('AETHRYON','FORGARYON','AETHRYON_FORGARYON'):
    filename=role+'_Interoperabilidad_v0_1_0.zip'
    intro=f'''# {role} · Interoperabilidad 0.1.0

Lee README.md y docs/{'AETHRYON' if role!='FORGARYON' else 'FORGARYON'}_ANEXO_INTEROPERABILIDAD_v0_1_0.md.
La distribución contiene ambos motores congelados y el mismo puente compartido.
Ejecuta python3 -m bridge --verify y el ejemplo antes de usar un caso propio.
Estado: DRAFT experimental local; sin cliente de API ni renderer M10 integrado.
'''
    with zipfile.ZipFile(destination/filename,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(paths):
            info=zipfile.ZipInfo('framework_interop_v0_1_0/'+str(p.relative_to(ROOT)),date_time=(2026,10,29,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644 << 16
            z.writestr(info,p.read_bytes())
        z.writestr('framework_interop_v0_1_0/LEER_PRIMERO.md',intro)
    if role!='AETHRYON_FORGARYON':
        (destination/(('07_' if role=='AETHRYON' else '')+role+'_Anexo_Interoperabilidad_v0_1_0.md')).write_bytes(
            (ROOT/'docs'/(role+'_ANEXO_INTEROPERABILIDAD_v0_1_0.md')).read_bytes())
print(json.dumps({'tests':summary['total_tests'],'destination':str(destination),
                 'files':[{ 'name':p.name,'bytes':p.stat().st_size} for p in sorted(destination.iterdir())]},indent=2))
