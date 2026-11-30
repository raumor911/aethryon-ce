"""SPEKTR stage contract 0.2.1 — deterministic semantic checks.

Does not call any LLM, determine normative compliance, grant approval or alter
FORGARYON's calculation engine. Input is a provider-neutral JSON object.
"""
from __future__ import annotations
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ("STRATOS", "AXON", "MORPHO")
STATUSES = {"known", "estimated", "unknown", "not_applicable"}
DOMAINS = {"architecture_modular", "construction", "software", "business", "operations", "other"}
GRADES = {"A", "E", "I", "O", "U", "X"}
GENERIC = {"depends_on", "conflicts_with"}

class StageContractError(ValueError):
    pass


def _ids(items: Any, name: str) -> dict[str,dict]:
    if not isinstance(items, list): raise StageContractError(f"{name} must be a list")
    d: dict[str,dict] = {}
    for x in items:
        if not isinstance(x, dict) or not isinstance(x.get('id'), str) or not x['id']:
            raise StageContractError(f"{name}: invalid id")
        if x['id'] in d: raise StageContractError(f"{name}: duplicate ID {x['id']}")
        d[x['id']] = x
    return d


def _refs(vals: Any, valid: set[str], where: str, nonempty: bool=False):
    if not isinstance(vals, list) or (nonempty and not vals): raise StageContractError(f"{where}: references missing")
    if len(set(vals)) != len(vals) or any(x not in valid for x in vals):
        raise StageContractError(f"{where}: unknown or duplicated reference")


def _status(obj:dict, where:str):
    if obj.get('status') not in STATUSES: raise StageContractError(f"{where}: status invalid")


def decimal_string(value: Any, field: str) -> Decimal:
    if not isinstance(value, str) or not value or value.startswith('-'):
        raise StageContractError(f"{field}: requires nonnegative decimal string")
    if not all(c in '0123456789.' for c in value) or value.count('.') > 1:
        raise StageContractError(f"{field}: invalid decimal representation")
    try: result=Decimal(value)
    except InvalidOperation as e: raise StageContractError(f"{field}: invalid decimal") from e
    if not result.is_finite() or result < 0: raise StageContractError(f"{field}: invalid quantity")
    return result


def _stage(stage:dict, expected:str):
    if not isinstance(stage,dict) or stage.get('schema_version')!='SPEKTR-STAGE-0.2.1' or stage.get('agent_id')!='SPEKTR_'+expected:
        raise StageContractError(f"{expected}: incompatible stage envelope")
    if stage.get('domain') not in DOMAINS: raise StageContractError('unsupported domain')
    if not isinstance(stage.get('revision'),int) or isinstance(stage['revision'],bool) or stage['revision'] < 1:
        raise StageContractError('invalid revision')
    if stage.get('stage_status') not in ('proposed','blocked','requires_review'):
        raise StageContractError('invalid stage_status')
    if not stage.get('case_id') or not isinstance(stage.get('payload'),dict): raise StageContractError('invalid case or payload')
    if not isinstance(stage.get('input_refs'),list) or not stage['input_refs']:
        raise StageContractError('missing input reference')
    prov=stage.get('model_provenance',{})
    if prov.get('provider') not in ('openai','anthropic','human','other'):
        raise StageContractError('provider is not an approved provenance value')
    for k in ('model','prompt_version'):
        if not isinstance(prov.get(k),str) or not prov[k]: raise StageContractError('missing provenance '+k)


def validate_stages(stratos:dict,axon:dict,morpho:dict,case:dict,external_evidence:list[dict]) -> dict:
    """Validate stage chain and compute only declared decimal technical dimensions.

    Structural validation against schemas must also be performed by the host;
    this function ensures semantic relationships not expressible in JSON Schema.
    It DOES NOT emit an approved handoff or make external actions eligible.
    """
    for who,doc in zip(AGENTS,(stratos,axon,morpho)):
        _stage(doc,who)
        if doc['case_id']!=case.get('case_id') or doc['domain']!=case.get('domain'):
            raise StageContractError(f'{who}: case/domain mismatch')
    if not (stratos['revision']==axon['revision']==morpho['revision']):
        raise StageContractError('revision mismatch')
    evidence=_ids(external_evidence,'evidence')
    allowed=set(evidence)
    sp=stratos['payload'];ap=axon['payload'];mp=morpho['payload']
    policy=json.loads((ROOT/'policies'/'agent-execution-policy.json').read_text())
    media_expected=policy['stratos_domain_media'].get(case['domain'],[])
    media_list=sp.get('context_media',[])
    if [m.get('medium') for m in media_list]!=media_expected:
        raise StageContractError('context media taxonomy incomplete or unordered')
    for medium in media_list:
        _status(medium,'context medium');_refs(medium.get('evidence_ids'),allowed,'context medium evidence')
        if medium['status']=='not_applicable' and not medium.get('non_applicability_reason'):
            raise StageContractError('not_applicable medium needs reason')
        for finding in medium['findings']:
            _status(finding,'finding');_refs(finding.get('evidence_ids'),allowed,'finding evidence')
    needs=_ids(sp.get('needs'), 'needs')
    if not needs: raise StageContractError('STRATOS: no needs')
    for x in needs.values():
        _status(x,'need');_refs(x.get('evidence_ids'),allowed,'need evidence')
        if not x.get('acceptance_criterion'): raise StageContractError('need lacks acceptance criterion')
    constraints=_ids(sp.get('constraints'), 'constraints')
    for x in constraints.values():_status(x,'constraint');_refs(x.get('evidence_ids'),allowed,'constraint evidence')
    causal=_ids(sp.get('causal_chain'),'causal_chain')
    if not causal: raise StageContractError('sociogram absent')
    for x in causal.values():
        _status(x,'causal_chain');_refs(x.get('evidence_ids'),allowed,'causal evidence')
    for axis,value in sp.get('scope_axes',{}).items():
        _status(value,axis);_refs(value.get('evidence_ids'),allowed,'scope axis evidence')
    reqs=_ids(ap.get('requirements'),'requirements')
    if not reqs:raise StageContractError('AXON: missing requirements')
    for r in reqs.values():
        _status(r,'requirement');_refs(r.get('need_ids'),set(needs),'requirement needs',True)
        _refs(r.get('evidence_ids'),allowed,'requirement evidence')
        if not r.get('verification'):raise StageContractError('requirement verification absent')
    nodes=_ids(ap.get('system_nodes'),'system_nodes')
    if not nodes:raise StageContractError('AXON: missing system tree')
    roots=[]
    for x in nodes.values():
        _status(x,'node');_refs(x.get('requirement_ids'),set(reqs),'node requirements',True)
        _refs(x.get('evidence_ids'),allowed,'node evidence')
        parent=x.get('parent_id')
        if parent is None:
            if x.get('level')!=0 or x.get('kind')!='system':raise StageContractError('root level mismatch')
            roots.append(x['id'])
        else:
            if parent not in nodes:raise StageContractError('missing parent')
            if nodes[parent]['level']!=x['level']-1:raise StageContractError('inconsistent tree depth')
        seen={x['id']};cur=parent
        while cur is not None:
            if cur in seen:raise StageContractError('system tree parent cycle')
            seen.add(cur);cur=nodes[cur].get('parent_id')
    if len(roots)!=1:raise StageContractError('expected one root')
    dimensions={}
    rule_ids=set()
    for rule in ap.get('dimension_rules',[]):
        rid=rule.get('id')
        if rid in rule_ids:raise StageContractError('duplicate dimension rule')
        rule_ids.add(rid)
        if rule.get('component_id') not in nodes:raise StageContractError('dimension rule for missing node')
        _status(rule,'dimension rule');_refs(rule.get('evidence_ids'),allowed,'dimension evidence')
        if rule['status'] in ('unknown','not_applicable'):
            if rule.get('inputs'):raise StageContractError('unknown dimension cannot contain numeric inputs')
            continue
        args=rule.get('inputs',{})
        if rule.get('method')=='rectangle_area':
            if rule.get('output_unit')!='m2':raise StageContractError('rectangle output must be m2')
            x=decimal_string(args.get('length_m'), 'length_m'); y=decimal_string(args.get('width_m'),'width_m')
            if x==0 or y==0:raise StageContractError('positive rectangle dimensions required')
            with localcontext() as ctx:
                ctx.prec=50;out=x*y
        elif rule.get('method')=='capacity_product':
            x=decimal_string(args.get('count'),'count');y=decimal_string(args.get('quantity_per_unit'),'quantity_per_unit')
            with localcontext() as ctx:
                ctx.prec=50;out=x*y
            if not rule.get('output_unit'):raise StageContractError('unit missing')
        else:raise StageContractError('unauthorized dimension method')
        dimensions[rid]={'component_id':rule['component_id'],'value':format(out,'f'),'unit':rule['output_unit'],'status':rule['status']}
    for interface in ap.get('interfaces',[]):
        if interface.get('from') not in nodes or interface.get('to') not in nodes:
            raise StageContractError('interface unknown component')
        _refs(interface.get('requirement_ids'),set(reqs),'interface requirement',True)
    relations=set()
    for rel in mp.get('relations',[]):
        a,b=rel.get('from'),rel.get('to')
        if a not in nodes or b not in nodes or a==b:raise StageContractError('invalid morpho relation')
        _status(rel,'morpho relation');_refs(rel.get('evidence_ids'),allowed,'relation evidence')
        grade=rel.get('grade')
        if grade in GRADES and case['domain'] not in ('architecture_modular','construction'):
            raise StageContractError('Muther in nonspatial domain')
        if grade not in GRADES|GENERIC:raise StageContractError('unsupported relation')
        key=tuple(sorted([a,b])) if grade in GRADES|{'conflicts_with'} else (a,b)
        if key in relations:raise StageContractError('duplicate or contradictory relation')
        relations.add(key)
        if not rel.get('reason'):raise StageContractError('no relation rationale')
    alts=_ids(mp.get('alternatives'),'alternatives')
    if not alts:raise StageContractError('no candidate alternatives')
    for x in alts.values():
        _status(x,'alternative');_refs(x.get('component_ids'),set(nodes),'alternative components',True)
        _refs(x.get('requirement_ids'),set(reqs),'alternative requirements',True)
    for evaluation in mp.get('evaluations',[]):
        if evaluation.get('alternative_id') not in alts:raise StageContractError('evaluation unknown alternative')
        if evaluation.get('criterion_id') not in set(reqs)|set(constraints):raise StageContractError('evaluation unknown criterion')
        _refs(evaluation.get('evidence_ids'),allowed,'evaluation evidence')
        if evaluation.get('status') not in ('supported','unsupported','pending','not_applicable'):
            raise StageContractError('invalid assessment status')
    vb=mp.get('visualization_brief',{})
    if vb.get('is_engineering_proof') is not False:
        raise StageContractError('visualization is not engineering proof')
    _refs(vb.get('source_component_ids'),set(nodes),'visualization sources')
    unresolved=sorted(r['id'] for r in reqs.values() if r['critical'] and r['status']!='known')
    gaps=sorted(set(unresolved)|{x['constraint_id'] for x in mp.get('unresolved_constraints',[])})
    return {
        'schema_version':'SPEKTR-STAGE-VALIDATION-0.2.1',
        'case_id':case['case_id'],'revision':stratos['revision'],
        'stage_hashes':{name:hashlib.sha256(json.dumps(doc,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest() for name,doc in zip(AGENTS,(stratos,axon,morpho))},
        'dimension_results':dimensions,'critical_unresolved_requirement_ids':unresolved,
        'unresolved_references':gaps,'review_required':True,
        'gate_decisions_authorized':False,'forgaryon_execution_authorized':False,
        'external_action_authorized':False
    }
