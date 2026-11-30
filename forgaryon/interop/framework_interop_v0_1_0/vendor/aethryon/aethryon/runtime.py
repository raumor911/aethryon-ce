"""Strict JSON batch API, deterministic envelopes and date-cutoff controls."""
import hashlib
import json
from datetime import datetime
from decimal import Decimal, Context, localcontext, ROUND_HALF_EVEN
from pathlib import Path
from . import mathcore as m
from . import tactical as t

VERSION='0.1.0'
CONTEXT=Context(prec=50,rounding=ROUND_HALF_EVEN,Emin=-999999,Emax=999999)
OPS={fn.__name__:fn for fn in [m.sqs,m.nox,m.momentum,m.sas,m.index,m.kqs,m.recency,
     m.tessaryon,m.chain,m.nexaryon,m.pc,m.readiness,m.alignment,m.elytherion,m.etr,
     m.capacity_rate,m.gaussian,m.isc,m.blend,m.fic_post,m.isc_effect,m.smoothed_rate,
     m.vic,m.tyche_effective,m.cash_flow,m.valuation,m.expected_shortfall,m.evsi,m.credit,
     m.lsr,m.mcv,m.binary_scores,m.civ_fit,m.tyche,m.frequency,m.dcri,
     m.execution_convergence,m.resilience_impact,t.trade,t.size,t.regime,t.breakout]}


def normalize(obj):
    if isinstance(obj,Decimal):
        if not obj.is_finite(): raise ValueError('Non-finite output')
        return '0' if obj==0 else format(obj,'f').rstrip('0').rstrip('.') if '.' in format(obj,'f') else format(obj,'f')
    if isinstance(obj,dict): return {k:normalize(v) for k,v in obj.items()}
    if isinstance(obj,(tuple,list)): return [normalize(v) for v in obj]
    if isinstance(obj,float): raise ValueError('Binary float forbidden')
    return obj


def canonical(obj):
    return json.dumps(normalize(obj),ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)


def digest(obj): return hashlib.sha256(canonical(obj).encode()).hexdigest()


def has_null(obj):
    if obj is None: return True
    if isinstance(obj,dict): return any(has_null(v) for v in obj.values())
    if isinstance(obj,list): return any(has_null(v) for v in obj)
    return False


def calculate(op, args):
    with localcontext(CONTEXT):
        if op not in OPS: raise ValueError('Unsupported operation: '+op)
        if has_null(args) and not (op=='index' and args.get('name')=='CFS'):
            return {'status':'unknown','value':None,'reason':'Required component missing; no imputation'}
        value=OPS[op](**args)
        if isinstance(value,dict) and value.get('status')=='unknown':
            return normalize({'status':'unknown','value':value})
        return normalize({'status':'calculated','value':value})


def instant(value):
    if not isinstance(value,str): raise ValueError('ISO timestamp required')
    dt=datetime.fromisoformat(value.replace('Z','+00:00'))
    if dt.tzinfo is None: raise ValueError('Explicit timezone required')
    return dt


def code_hash():
    root=Path(__file__).parent
    return digest({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.py'))})


def run(job):
    if job.get('schema_version')!='1.0.0': raise ValueError('Unsupported batch schema')
    if job.get('core_version')!=VERSION: raise ValueError('Core version mismatch')
    cutoff=instant(job['evidence_cutoff'])
    if not isinstance(job.get('executor'),dict): raise ValueError('Executor passport required')
    if not job.get('source_manifest_sha256'): raise ValueError('Frozen source manifest required')
    manifest_path=Path(__file__).parent.parent/'SOURCE_MANIFEST.json'
    actual=hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    if job['source_manifest_sha256']!=actual: raise ValueError('Source manifest mismatch')
    manifest=json.loads(manifest_path.read_text())
    for item in manifest:
        data=(manifest_path.parent/item['snapshot']).read_bytes()
        if hashlib.sha256(data).hexdigest()!=item['sha256']:
            raise ValueError('Source snapshot modified: '+item['snapshot'])
    evidence={}
    for e in job['evidence']:
        if e['id'] in evidence: raise ValueError('Duplicate evidence id')
        if not e.get('source_reference') or not e.get('source_group') or not e.get('causal_group'):
            raise ValueError('Evidence provenance and groups required')
        if e['status'] not in {'observed','estimated','unknown','disputed','not_applicable'}:
            raise ValueError('Invalid evidence status')
        if e['status']=='estimated' and not (e.get('method') and e.get('assumptions')):
            raise ValueError('Estimated evidence needs method and assumptions')
        evidence[e['id']]=e
    results=[];ids=set()
    for task in job['tasks']:
        task_id=task['id']
        if task_id in ids: raise ValueError('Duplicate task id')
        ids.add(task_id)
        refs=task.get('evidence_ids',[])
        if any(ref not in evidence for ref in refs): raise ValueError('Unresolved evidence reference')
        if not refs and not (task.get('synthetic') is True and task.get('assumptions')):
            raise ValueError('Task requires evidence or declared synthetic assumptions')
        records=[evidence[ref] for ref in refs]
        dates=['fact_date','publication_date','available_at']
        if any(any(e.get(k) is None for k in dates) for e in records):
            out={'status':'WAITING_DATA','value':None,'reason':'Evidence chronology incomplete'}
        elif any(any(instant(e[k])>cutoff for k in dates) for e in records):
            out={'status':'EXCLUDED_AFTER_CUTOFF','value':None}
        elif any(e['status']=='disputed' for e in records):
            out={'status':'BLOCKED_CONTRADICTION','value':None}
        elif any(e['status'] in {'unknown','not_applicable'} for e in records):
            out={'status':'WAITING_DATA','value':None}
        else:
            try: out=calculate(task['op'],task['args'])
            except (ValueError,TypeError,KeyError,ArithmeticError) as exc:
                out={'status':'BLOCKED_CALCULATION','value':None,'reason':str(exc)}
        results.append({'id':task_id,'op':task['op'],'evidence_ids':refs,**out})
    payload={'core_version':VERSION,'schema_version':'1.0.0','input_sha256':digest(job),
             'code_sha256':code_hash(),'source_manifest_sha256':actual,
             'arithmetic':{'precision':50,'rounding':'ROUND_HALF_EVEN','representation':'decimal strings'},
             'results':results,'external_action_authorized':False}
    return {**payload,'result_sha256':digest(payload)}
