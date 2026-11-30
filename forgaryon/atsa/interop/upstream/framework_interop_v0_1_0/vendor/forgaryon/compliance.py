"""FORGARYON M02C: traceable applicability and material eligibility, not a legal certificate."""
import datetime
from decimal import Decimal as D, InvalidOperation

def _num(value):
    try:
        n = D(str(value))
    except (InvalidOperation, TypeError):
        return None
    return n if n.is_finite() and n >= 0 else None

def assess(project, rules):
    scope = project.get('regulatory_scope')
    if not isinstance(scope, dict):
        return {'status':'REVIEW','issues':['regulatory_scope missing'], 'rules':[], 'materials':[]}
    issues=[]; blocked=False; findings=[]; materials=[]
    loc=scope.get('jurisdiction',{})
    if loc.get('country')!='MX' or not loc.get('state') or not loc.get('municipality'):
        issues.append('Municipality, state and MX country required for local applicability')
    if not scope.get('use_cases') or not scope.get('declared_processes_complete') or not scope.get('declared_hazards_complete'):
        issues.append('Use case and complete process/hazard inventory required')
    tags=set(scope.get('use_cases',[])+scope.get('processes',[])+scope.get('hazards',[])+scope.get('features',[]))
    reviews={x.get('rule_id'):x for x in scope.get('rule_reviews',[]) if isinstance(x,dict)}
    checks={(x.get('rule_id'),x.get('check_id')):x for x in scope.get('checks',[]) if isinstance(x,dict)}
    evidence={x.get('id') for x in project.get('evidence',[])}
    for rule in rules:
        if not tags.intersection(rule['trigger_tags']) and not rule.get('always_review'): continue
        rid=rule['id']; review=reviews.get(rid)
        status='REVIEW'
        if not review:
            issues.append(rid+': applicability review missing')
        elif review.get('applicability') not in ('applies','not_applies') or not review.get('reviewer') or review.get('evidence_id') not in evidence or not review.get('source_checked_on'):
            issues.append(rid+': applicability, reviewer or source evidence incomplete')
        else:
            try: datetime.date.fromisoformat(review['source_checked_on'])
            except (ValueError, TypeError): issues.append(rid+': invalid source check date')
            else:
                if review['applicability']=='not_applies':
                    if rid=='LOCAL-CONSTRUCTION-PC': issues.append(rid+': local authority review cannot be waived')
                    elif not review.get('rationale'): issues.append(rid+': nonapplicability needs rationale')
                    else: status='NOT_APPLICABLE_REVIEWED'
                else:
                    status='PASS'
                    for check_id in rule['checks']:
                        check=checks.get((rid,check_id))
                        if not check or check.get('status')=='pending' or check.get('evidence_id') not in evidence:
                            issues.append(rid+'/'+check_id+': evidence or check pending');status='REVIEW'
                        elif check.get('status')=='failed':
                            issues.append(rid+'/'+check_id+': failed');blocked=True;status='BLOCKED'
                        elif check.get('status')!='met':
                            issues.append(rid+'/'+check_id+': invalid status');status='REVIEW'
        findings.append({'rule_id':rid,'status':status,'source':rule['source'],'scope_note':rule['scope_note']})
    for zone in scope.get('material_zones',[]):
        zid=zone.get('id'); required=zone.get('required_properties',[])
        if not zid or not required or not zone.get('options'):
            issues.append(str(zid)+': material zone incomplete');continue
        ranked=[]; chosen=None
        for option in zone['options']:
            props=option.get('properties',{})
            failed=[k for k in required if props.get(k) is False]
            pending=[k for k in required if props.get(k) is not True and k not in failed]
            cost=_num(option.get('installed_cost'))
            upkeep=_num(option.get('annual_maintenance'))
            years=_num(scope.get('comparison_years'))
            life=_num(option.get('service_life_years'))
            tco=cost+years*upkeep if None not in (cost,upkeep,years,life) and life>=years and years>0 else None
            state='REJECTED' if failed else 'PENDING' if pending or option.get('evidence_id') not in evidence or tco is None else 'ELIGIBLE'
            row={'id':option.get('id'),'status':state,'failed':failed,'pending':pending,'lifecycle_cost':str(tco) if tco is not None else None}
            ranked.append(row)
            if option.get('id')==zone.get('selected_option_id'):chosen=row
        ranked.sort(key=lambda x:(x['status']!='ELIGIBLE',D(x['lifecycle_cost']) if x['lifecycle_cost'] else D('Infinity')))
        cheapest=next((x for x in ranked if x['status']=='ELIGIBLE'),None)
        if not chosen:
            issues.append(str(zid)+': selected option missing')
        elif chosen['status']=='REJECTED':
            blocked=True;issues.append(str(zid)+': selected material fails required property')
        elif chosen['status']!='ELIGIBLE':
            issues.append(str(zid)+': selected material needs evidence or comparable lifecycle inputs')
        elif not zone.get('technical_approval'):
            issues.append(str(zid)+': technical approval pending')
        if chosen and cheapest and chosen['status']=='ELIGIBLE' and chosen['id']!=cheapest['id'] and not zone.get('economic_deviation_reason'):
            issues.append(str(zid)+': selected option costs more over horizon; document technical or client reason')
        if chosen and chosen['status']=='ELIGIBLE':
            option=next((o for o in zone['options'] if o.get('id')==chosen['id']),{})
            pid=option.get('quoted_price_id')
            linked=zone.get('line_ids',[])
            lines=[line for line in project.get('lines',[]) if line.get('id') in linked and line.get('scope')=='included']
            if not linked or len(lines)!=len(linked) or not pid or not any(r.get('price_id')==pid for line in lines for r in line.get('resources',[])):
                issues.append(str(zid)+': selected material not linked to an included cost recipe')
        materials.append({'zone_id':zid,'selected':zone.get('selected_option_id'),
                          'lowest_lifecycle_cost_eligible':cheapest['id'] if cheapest else None,
                          'candidates':ranked})
    required_zones=set(scope.get('required_material_zones',[]))
    actual_zones={z.get('id') for z in scope.get('material_zones',[])}
    if not required_zones or not scope.get('material_zones'):issues.append('Material zone inventory not defined')
    elif required_zones-actual_zones:issues.append('Required material zones missing: '+','.join(sorted(required_zones-actual_zones)))
    status='BLOCKED' if blocked else 'REVIEW' if issues else 'PASS'
    return {'status':status,'issues':issues,'rules':findings,'materials':materials,
            'note':'Screening and evidence ledger only; professional design, permits and authority review remain separate.'}
