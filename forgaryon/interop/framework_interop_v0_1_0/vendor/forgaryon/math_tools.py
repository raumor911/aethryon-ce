"""Optional deterministic utilities. No engineering sizing or probability calibration."""
from decimal import Decimal as D
from engine import number,Invalid,money

def cashflow(periods):
    # End-of-period cash deficit, no interest capitalization; convention is explicit.
    balance=D(0);interest=D(0);ledger=[]
    for t in periods:
        balance+=number(t['outflow'],'outflow')-number(t['inflow'],'inflow')
        charge=max(D(0),balance)*number(t['rate'],'period rate');interest+=charge
        ledger.append({'period':t['id'],'deficit':str(max(D(0),balance)),'interest':str(charge)})
    return {'finance':money(interest),'periods':ledger,'convention':'end-period deficit; no capitalization'}

def electrical(equipment):
    connected=D(0);demand=D(0);daily=D(0)
    for e in equipment:
        kw=number(e['kw'],'kw');qty=number(e['count'],'count');hours=number(e['hours_per_day'],'hours');duty=number(e['duty_cycle'],'duty');sim=number(e['simultaneity'],'simultaneity')
        if hours>24 or duty>1 or sim>1:raise Invalid('invalid electrical factors')
        connected+=kw*qty;demand+=kw*qty*sim;daily+=kw*qty*hours*duty
    return {'connected_kw':str(connected),'scenario_demand_kw':str(demand),'daily_kwh':str(daily),'scope':'scenario only; no conductor, breaker, inrush, power factor or regulatory sizing'}

def backtest(rows):
    if not rows:raise Invalid('empty validation sample')
    ids=[r['project_id'] for r in rows]
    if len(ids)!=len(set(ids)):raise Invalid('project revisions cannot be independent cases')
    errors=[]
    for r in rows:
        if r.get('comparable') is not True:raise Invalid('scope/date/tax basis not reconciled')
        actual=number(r['reference'],'reference',True);estimate=number(r['estimate'],'estimate');errors.append((estimate-actual)/actual)
    n=len(errors);abses=sorted(abs(e) for e in errors)
    median=(abses[n//2] if n%2 else (abses[n//2-1]+abses[n//2])/2)
    # nearest-rank empirical percentile, not a forecast probability.
    rank=int((D('.9')*n).to_integral_value(rounding='ROUND_CEILING'))-1
    k=sum(abs(e)<=D('.05') for e in errors)
    return {'n':n,'bias':str(sum(errors)/n),'median_absolute_error':str(median),'p90_absolute_error':str(abses[rank]),'within_5pct':k,'fraction_within_5pct':str(D(k)/n),'claim':'descriptive only; no guarantee or statistical certification'}
