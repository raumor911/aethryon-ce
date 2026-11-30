"""K8 experimental arithmetic. No broker connection or execution permission."""
from decimal import Decimal as D, ROUND_FLOOR
from .mathcore import number, vector, integer


def floor_nonnegative(x):
    return max(0,int(x.to_integral_value(rounding=ROUND_FLOOR)))


def trade(quantity, entry, stop_exit, target_exit, commission, vat, fixed_buy, fixed_sell):
    q=integer(quantity,1,1000000000)
    e,s,t=number(entry),number(stop_exit),number(target_exit)
    c=number(commission,0,1)*(1+number(vat,0,1))
    fb,fs=number(fixed_buy,0),number(fixed_sell,0)
    if not 0<s<e<t or c>=1: raise ValueError('Require 0 < stop < entry < target and fee < 1')
    debit=q*e*(1+c)+fb
    stop=q*s*(1-c)-fs
    target=q*t*(1-c)-fs
    loss,gain=debit-stop,target-debit
    gross=q*(t-e)
    return {'commission_including_vat':c,'debit':debit,'stop_credit':stop,'target_credit':target,
            'loss':loss,'gain':gain,'RR_net':gain/loss,'cost_drag':(gross-gain)/gross,
            'breakeven_price_gain':(1+c)/(1-c)-1,'p_BE':loss/(gain+loss),
            'external_action_authorized':False}


def size(cash, equity, entry, stop_exit, target_exit, commission, vat, fixed_buy, fixed_sell,
         risk_budget, reserve, concentration_limit, existing_value, adv20, liquidity_fraction):
    c,e,p,s=number(cash,0),number(equity,0),number(entry),number(stop_exit)
    if not 0<s<p: raise ValueError('Require 0 < stop < entry')
    fee=number(commission,0,1)*(1+number(vat,0,1))
    if fee>=1: raise ValueError('Fee must be <1')
    fb,fs=number(fixed_buy,0),number(fixed_sell,0)
    risk,res=number(risk_budget,0),number(reserve,0)
    w,old=number(concentration_limit,0,1),number(existing_value,0)
    adv,phi=number(adv20,0),number(liquidity_fraction,0,1)
    cost=p*(1+fee)
    unit_loss=cost-s*(1-fee)
    limits={'cash':floor_nonnegative((c-fb-res)/cost),
            'risk':floor_nonnegative((risk-fb-fs)/unit_loss),
            'concentration':floor_nonnegative((w*e-old)/cost),
            'liquidity':floor_nonnegative(phi*adv/cost)}
    q=min(limits.values())
    return {'q':q,'limits':limits,'status':'WAIT' if q==0 else 'ARITHMETICALLY_FEASIBLE',
            'economics':trade(q,entry,stop_exit,target_exit,commission,vat,fixed_buy,fixed_sell) if q else None,
            'external_action_authorized':False}


def regime(closes):
    # The twenty-session slope of SMA200 requires 220 observations, not just 200.
    if len(closes)<220: return {'regime':'UNKNOWN','required_observations':220}
    cs=vector(closes,lo=0,hi=None)
    ma50=sum(cs[-50:])/50
    ma200=sum(cs[-200:])/200
    previous=sum(cs[-220:-20])/200
    slope=ma200-previous
    state='BULL' if cs[-1]>ma200 and ma50>ma200 and slope>0 else 'DEFENSIVE' if cs[-1]<ma200 and ma50<ma200 else 'NEUTRAL'
    return {'regime':state,'MA50':ma50,'MA200':ma200,'slope200':slope}


def breakout(closes, highs, volumes):
    if len(closes)!=len(highs) or len(closes)!=len(volumes): raise ValueError('Series must align')
    if len(closes)<50: return {'signal':None,'status':'unknown'}
    cs,hs,vs=(vector(x,lo=0,hi=None) for x in [closes,highs,volumes])
    if any(c>h for c,h in zip(cs,hs)): raise ValueError('Close exceeds high')
    prior=sorted(vs[-21:-1]);median=(prior[9]+prior[10])/2
    return {'signal':cs[-1]>max(hs[-21:-1]) and cs[-1]>sum(cs[-50:])/50 and vs[-1]>=D('1.30')*median,
            'execution_timing':'not_before_next_session'}
