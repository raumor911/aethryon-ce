"""Budget fit controls. A tolerance never changes a calculated selling price."""
from decimal import Decimal as D

def assess(project,totals,number,money,Invalid):
    stage=project.get('estimate_stage','preliminary')
    if stage not in ('preliminary','final_quote'):raise Invalid('estimate_stage must be preliminary or final_quote')
    band=D('.15') if stage=='preliminary' else D('.05')
    if project.get('budget') is None:
        return {'status':'NOT_ASSESSED','stage':stage,'band':str(band),'reason':'client budget not provided','final_fit':False}
    b=number(project['budget'],'client budget',True)
    basis=project.get('budget_basis','gross')
    if basis not in ('net','gross'):raise Invalid('budget_basis must be net or gross')
    price=D(totals['sale_total'] if basis=='gross' else totals['sale_net'])
    delta=(price-b)/b
    status='ABOVE_BAND' if delta>band else 'BELOW_BAND' if delta < -band else 'WITHIN_BAND'
    # Drivers show recorded direct totals from run output, appended by engine.
    return {'status':status,'stage':stage,'budget_basis':basis,'client_budget':money(b),'calculated_price':money(price),'difference':money(price-b),'over_budget':price>b,'gap':money(max(D(0),price-b)),'deviation':str(delta),'band':str(band),'lower_bound':money(b*(1-band)),'upper_bound':money(b*(1+band)),'above_band_amount':money(max(D(0),price-b*(1+band))),'final_fit':price<=b*D('1.05'),'requires_budget_acceptance':price>b,'precision_status':'separate from budget fit; predictive precision unvalidated','rule':'Do not lower price, pad cheaper scopes or reduce 40 percent markup to fit.'}

def compare_alternative(base,candidate,run_fn):
    """Recalculate an explicitly designed candidate; never drop essential scope silently."""
    def coverage(p):return {t for l in p['lines'] if l.get('scope')=='included' for t in l.get('coverage',[])}
    removed=coverage(base)-coverage(candidate)
    essential=set(base.get('essential_coverage',[]))
    if removed & essential:raise ValueError('alternative removes essential coverage: '+','.join(sorted(removed&essential)))
    for key in ('currency','budget','budget_basis','estimate_stage'):
        if base.get(key)!=candidate.get(key):raise ValueError('alternative comparison basis changed: '+key)
    if base['commercial']!=candidate['commercial']:raise ValueError('alternative changed commercial policy; compare scope at same rules')
    if not candidate.get('alternative_reason'):raise ValueError('alternative must explain changed scope')
    a=run_fn(base);b=run_fn(candidate)
    if a['totals'] is None or b['totals'] is None:raise ValueError('blocked project cannot produce alternative savings')
    amount=D(a['totals']['sale_total'])-D(b['totals']['sale_total'])
    return {'removed_coverage':sorted(removed),'reason':candidate['alternative_reason'],'saving_total_mxn':str(amount),'base_total':a['totals']['sale_total'],'candidate_total':b['totals']['sale_total'],'budget_analysis':b.get('budget_analysis'),'requires_scope_acceptance':True,'candidate_result':b}
