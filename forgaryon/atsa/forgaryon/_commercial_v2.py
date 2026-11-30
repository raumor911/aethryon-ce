"""FORGARYON commercial models, amounts in Decimal. No tax/legal advice."""
from decimal import Decimal as D

def calculate(direct_lines, c, number, money, Invalid):
    direct=sum((amount for line,amount in direct_lines),D(0))
    model=c.get('commercial_model','standard_company')
    i=number(c.get('indirect_rate'),'indirect');fixed=number(c.get('indirect_fixed'),'fixed indirect')
    if i and fixed:raise Invalid('choose percentage or fixed indirect model')
    def base(flag):return sum((amount for line,amount in direct_lines if line.get(flag,True)),D(0))
    indirect=base('indirect_eligible')*i+fixed
    if model=='historical_additive':
        finance=base('finance_eligible')*number(c.get('finance_rate'),'finance rate')+number(c.get('finance_fixed'),'finance')
        risk=number(c.get('risk_fixed'),'risk');cost=direct+indirect+finance+risk
        utility=base('profit_eligible')*number(c.get('profit_rate'),'profit')
        commission_rate=number(c.get('commission_rate'),'commission')
        if c.get('commission_basis')!='profit_internal':raise Invalid('historical additive commission must be explicit internal profit basis')
        if commission_rate>=1:raise Invalid('commission must be less than one')
        sale=cost+utility
        commission=utility*commission_rate
    elif model=='standard_company':
        finance=number(c.get('finance_fixed'),'finance');risk=number(c.get('risk_fixed'),'risk');cost=direct+indirect+finance+risk
        rate=number(c.get('profit_rate'),'profit');commission_rate=number(c.get('commission_rate'),'commission')
        if commission_rate>=1:raise Invalid('commission must be less than one')
        mode=c.get('profit_mode');basis=c.get('commission_basis','sale_grossup')
        if basis=='sale_grossup':
            if mode=='markup':sale=cost*(1+rate)/(1-commission_rate)
            elif mode=='margin':
                if rate+commission_rate>=1:raise Invalid('margin plus commission must be less than 1')
                sale=cost/(1-rate-commission_rate)
            else:raise Invalid('unknown profit mode')
            commission=sale*commission_rate
        elif basis=='profit_internal':
            if mode!='markup':raise Invalid('internal profit commission supports markup only')
            profit=cost*rate
            if c.get('protect_company_markup_after_commission') is True:profit=profit/(1-commission_rate)
            sale=cost+profit;commission=profit*commission_rate
        else:raise Invalid('unknown commission basis')
        utility=sale-cost
    else:raise Invalid('unknown commercial_model')
    if cost<=0:raise Invalid('positive full production cost required')
    vat=number(c.get('vat'),'vat')
    if vat>1:raise Invalid('VAT fraction must be <=1')
    sale=D(money(sale));tax=D(money(sale*vat));total=sale+tax
    profit=sale-cost;retained=profit-commission
    return {'commercial_model':model,'direct':money(direct),'indirect':money(indirect),'finance':money(finance),'risk':money(risk),'cost':money(cost),'production_cost':money(cost),'sale_net':money(sale),'vat':money(tax),'sale_total':money(total),'gross_profit':money(profit),'commission':money(commission),'profit_after_commission':money(retained),'markup_on_production_cost':str(profit/cost),'margin_on_sale_net':str(profit/sale),'retained_markup_on_cost':str(retained/cost),'rounding':'round direct lines then sale net then tax; HALF_UP','indirect_base':money(base('indirect_eligible')),'profit_basis':('eligible direct' if model=='historical_additive' else 'full production cost')}
