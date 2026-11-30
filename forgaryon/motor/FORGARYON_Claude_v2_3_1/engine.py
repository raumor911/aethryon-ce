"""FORGARYON OS 2.0.0 - deterministic reference runtime, Python standard library."""
import argparse, copy, datetime, decimal, hashlib, json, pathlib, sys
from decimal import Decimal as D
VERSION='2.3.0'
class Invalid(ValueError): pass
def number(v, field, positive=False):
    if isinstance(v,bool) or v is None: raise Invalid(f'{field}: numeric value required')
    try: n=D(str(v))
    except decimal.InvalidOperation: raise Invalid(f'{field}: invalid number')
    if not n.is_finite() or n<0 or (positive and n==0): raise Invalid(f'{field}: nonnegative finite number required')
    return n
def money(v): return str(v.quantize(D('.01'),rounding=decimal.ROUND_HALF_UP))
def fingerprint(v): return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def unique(rows, field='id'):
    ids=[r[field] for r in rows]
    if len(ids)!=len(set(ids)): raise Invalid(f'duplicate {field}')
def quantity(g):
    kind=g['kind']; a=lambda k, pos=False:number(g.get(k),k,pos)
    if kind=='manual': return a('value'),g['unit']
    if kind=='area': return a('length')*a('width'),'m2'
    if kind=='perimeter': return 2*(a('width')+a('height')),'m'
    if kind=='three_sides': return a('width')+2*a('height'),'m'
    if kind=='walls':
        total=2*(a('length')+a('width'))*a('height')-a('openings')
        if total<0: raise Invalid('openings exceed wall area')
        return total,'m2'
    if kind=='sum_lengths': return sum((number(x,'length') for x in g['lengths']),D(0)),'m'
    raise Invalid('unknown generator '+str(kind))
def match_price(p):
    # A reported match is checked field by field; engineering acceptance is not inferred.
    required=['source','date','currency','purchase_unit','content_unit','tax_basis','spec_expected','spec_observed','match','stock','freight_status']
    if any(k not in p or p[k] in ('',None) for k in required): raise Invalid('incomplete price evidence')
    datetime.date.fromisoformat(p['date'])
    if p['currency']!='MXN': raise Invalid('convert foreign price in a documented separate version first')
    if p['match'] not in ('exact','equivalent'): raise Invalid('price not comparable')
    if p['match']=='exact' and p['spec_expected']!=p['spec_observed']: raise Invalid('false exact specification match')
    if p['match']=='equivalent' and not p.get('equivalence_approval'): raise Invalid('equivalence not approved')
    if p['tax_basis'] not in ('net','gross'): raise Invalid('unknown price tax basis')
    price=number(p.get('amount'),'price'); vat=number(p.get('vat'),'price vat')
    if vat>1: raise Invalid('vat must be fraction')
    net=price/(1+vat) if p['tax_basis']=='gross' else price
    return (net+number(p.get('freight'),'freight')+number(p.get('nonrecoverable'),'nonrecoverable'))/number(p.get('content'),'content',True)
def run(project):
    """No writes, network or side effects. Return a complete audited result or explicit block."""
    audit=[]; problems=[]; output=[]; totals=None; budget_analysis=None; compliance_analysis=None
    def log(module,status,detail):audit.append({'module':module,'status':status,'detail':detail})
    try:
        if project.get('schema_version') not in (VERSION,'2.2.0','2.1.0','2.0.0'): raise Invalid('unsupported schema_version')
        for k in ('project_id','scope_version','date','currency','design','prices','lines','commercial','evidence'):
            if k not in project: raise Invalid('missing '+k)
        if project['currency']!='MXN': raise Invalid('project currency must be MXN')
        datetime.date.fromisoformat(project['date'])
        if not project['lines'] or not any(x.get('scope')=='included' for x in project['lines']): raise Invalid('no included scope lines')
        if any(x.get('scope') not in ('included','excluded') for x in project['lines']):raise Invalid('invalid scope status')
        unique(project['prices']);unique(project['lines']);unique(project['evidence'])
        evidence={e['id'] for e in project['evidence']}
        log('M00','PASS','Version and identifiers checked')
        design=project['design']
        unresolved=[x for x in design.get('issues',[]) if x.get('status')!='resolved']
        if not design.get('basis'):raise Invalid('design basis required')
        log('M01','PASS','Intake and evidence registered')
        log('M02','PROVISIONAL' if unresolved or design.get('status')!='confirmed' else 'PASS','Design recorded; runtime does not infer structure from imagery')
        if project.get('schema_version')==VERSION:
            from compliance import assess as assess_compliance
            rules=json.loads((pathlib.Path(__file__).parent/'regulatory_rules.json').read_text())['rules']
            compliance_analysis=assess_compliance(project,rules)
            log('M02C',compliance_analysis['status'],'Regulatory and material screening; no certification issued')
            if compliance_analysis['status']=='BLOCKED': raise Invalid('selected scope or material fails a declared mandatory technical check')
        generated={}
        for item in project['lines']:
            if item.get('scope')=='excluded':continue
            q,u=quantity(item['generator'])
            if u!=item['unit']:raise Invalid('generator unit mismatch')
            generated[item['id']]=(q,u)
        log('M03','PASS','Quantity generators and units checked')
        price_map={}
        for p in project['prices']:
            if p.get('evidence_id') not in evidence:raise Invalid('price evidence ID missing')
            price_map[p['id']]=match_price(p)
        log('M04','PASS','Prices normalized; source and date recorded, not independently verified by engine')
        covered=set()
        for line in project['lines']:
            if line.get('scope')=='excluded':
                output.append({'id':line['id'],'excluded':True});continue
            if line.get('evidence_id') not in evidence:raise Invalid('quantity evidence missing')
            for token in line.get('coverage',[]):
                if token in covered:raise Invalid('duplicate coverage '+token)
                covered.add(token)
            qty,unit=generated[line['id']]
            if unit!=line['unit']:raise Invalid('generator unit mismatch')
            if line.get('cut_case') not in (None,'A','B'):raise Invalid('invalid cut_case')
            if line.get('cut_case'):
                if not line.get('technical_basis'):raise Invalid('cut classification requires technical basis')
                if line['cut_case']=='B' and not line.get('reinforcement_design'):raise Invalid('case B requires reinforcement design')
            if line.get('cost_basis')!='direct': raise Invalid('only direct recipes; do not re-markup selling price')
            group={'material':D(0),'labor':D(0),'equipment':D(0),'subcontract':D(0)};details=[]
            unique(line.get('resources',[]))
            for r in line.get('resources',[]):
                category=r['category']
                if category not in group:raise Invalid('unknown resource category')
                rate=price_map[r['price_id']]
                price=next(p for p in project['prices'] if p['id']==r['price_id'])
                if price['content_unit']!=r['unit']:raise Invalid('resource price unit mismatch')
                mode=r['mode']
                if mode=='consumption':
                    consumption=number(r.get('consumption'),'consumption');w=number(r.get('waste',0),'waste')
                    amount=qty*consumption*(1+w)*rate
                elif mode=='productivity':
                    if category!='labor':raise Invalid('productivity reserved for labor')
                    amount=qty/number(r.get('output_per_period'),'output_per_period',True)*rate
                elif mode=='pack_project':
                    # Whole packs per project/line; remaining stock is not credited automatically.
                    need=qty*number(r.get('consumption'),'consumption')*(1+number(r.get('waste',0),'waste'))
                    pack=number(r.get('pack_size'),'pack_size',True)
                    amount=(need/pack).to_integral_value(rounding=decimal.ROUND_CEILING)*pack*rate
                else:raise Invalid('unknown resource mode')
                group[category]+=amount; details.append({'id':r['id'],'amount_unrounded':str(amount)})
            for a in line.get('allowances',[]):
                if a['base'] not in group:raise Invalid('unknown allowance base')
                # Only original resource category base; allowances never compound silently.
                details.append({'id':a['id'],'amount_unrounded':str(group[a['base']]*number(a['rate'],'allowance rate'))})
            if not details:raise Invalid('included line without recipe')
            subtotal=sum((D(x['amount_unrounded']) for x in details),D(0))
            output.append({'id':line['id'],'description':line['description'],'quantity':str(qty),'unit':unit,'direct_unrounded':str(subtotal),'direct':money(subtotal),'resources':details})
        missing=set(design.get('required_coverage',[]))-covered
        if missing:raise Invalid('missing scope coverage '+','.join(sorted(missing)))
        log('M05','PASS','Resources, purchasing and recipe totals calculated')
        from commercial import calculate
        line_map={line['id']:line for line in project['lines']}
        direct_lines=[(line_map[x['id']],D(x['direct'])) for x in output if not x.get('excluded')]
        commercial=project['commercial']
        if project.get('schema_version') in ('2.1.0','2.2.0','2.3.0'):
            if commercial.get('commercial_model')=='historical_additive':
                if project.get('purpose')!='historical_reproduction':raise Invalid('historical mode is only for declared reproduction')
            elif commercial.get('profit_mode')!='markup' or number(commercial.get('profit_rate'),'profit')!=D('.40'):
                if not project.get('commercial_policy_override'):raise Invalid('CE policy requires 40 percent markup on full production cost')
        totals=calculate(direct_lines,commercial,number,money,Invalid)
        total=D(totals['sale_total'])
        if project.get('budget') is not None:totals['budget_gap']=money(max(D(0),total-number(project['budget'],'budget')))
        from budget import assess
        budget_analysis=assess(project,totals,number,money,Invalid)
        budget_analysis['direct_cost_drivers']=sorted([{'id':x['id'],'description':x['description'],'direct':x['direct']} for x in output if not x.get('excluded')],key=lambda x:D(x['direct']),reverse=True)[:5]
        log('M06','PASS','Indirects, finance, risk, profit, commission and tax calculated')
        log('M07','PASS','Arithmetic validated; empirical precision remains unvalidated')
        emit=project.get('purpose')!='historical_reproduction' and not unresolved and design.get('status')=='confirmed' and project.get('responsible_approval') is True and project.get('price_review_approved') is True
        if project.get('schema_version') in ('2.2.0','2.3.0'):
            emit=emit and project.get('estimate_stage')=='final_quote' and budget_analysis['status']!='NOT_ASSESSED' and budget_analysis.get('final_fit') is True
            if budget_analysis.get('over_budget') is True:emit=emit and project.get('budget_overrun_approval') is True
        if project.get('schema_version')==VERSION: emit=emit and compliance_analysis['status']=='PASS'
        state='E5' if emit else 'E3'
        log('M08','PASS' if emit else 'PROVISIONAL','Calculated data ready for agent draft; no document or external sending performed')
    except (ValueError,KeyError,TypeError,decimal.DecimalException) as ex:
        problems.append(str(ex));state='BLOCKED';log('VALIDATOR','FAIL',str(ex))
        totals=None # Never expose a partial total as complete.
    return {'runtime':VERSION,'project_id':project.get('project_id'),'scope_version':project.get('scope_version'),'input_sha256':fingerprint(project),'state':state,'precision_status':'UNVALIDATED_FOR_NEW_PROJECTS','lines':output,'budget_analysis':budget_analysis,'compliance_analysis':compliance_analysis,'totals':totals,'issues':problems,'audit':audit}
def scenarios(project,items):
    result={}
    for scenario in items:
        p=copy.deepcopy(project)
        for patch in scenario['patches']:
            target=p;keys=patch['path'].split('/')
            for key in keys[:-1]:target=target[int(key)] if isinstance(target,list) else target[key]
            last=keys[-1]
            if isinstance(target,list):target[int(last)]=patch['value']
            else:
                if last not in target:raise Invalid('unknown patch path')
                target[last]=patch['value']
        result[scenario['id']]=run(p)
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('project');parser.add_argument('--output',required=True);parser.add_argument('--scenarios');args=parser.parse_args()
    try:
        project=json.loads(pathlib.Path(args.project).read_text());result=run(project)
        if args.scenarios:result['scenarios']=scenarios(project,json.loads(pathlib.Path(args.scenarios).read_text()))
        pathlib.Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2))
        print(result['state']);sys.exit(2 if result['state']=='BLOCKED' else 0)
    except (OSError,ValueError,TypeError,KeyError) as ex:print(str(ex),file=sys.stderr);sys.exit(2)
