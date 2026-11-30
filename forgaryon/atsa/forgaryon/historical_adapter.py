"""Explicit adapter for commercial replay of aggregated direct costs; no recipe inference."""
import copy
from decimal import Decimal, Context, localcontext, ROUND_HALF_EVEN, ROUND_HALF_UP
from .calibration_engine import validate_context, CalibrationParameter
from ._quantification_v1.core_engine import ContractValidator, load_json, digest, PlanError
from .calibration_engine import ROOT
from ._commercial_v2 import calculate

def replay(request):
    ContractValidator(load_json((ROOT/'historical-replay.schema.json').read_text())).validate(request)
    c=request['calibration_context']
    profile, params=validate_context(c,domain=request['domain'],scope_id=request['scope_id'],
        currency=request['currency'],cutoff=request['evidence_cutoff'])
    if c['mode']!='historical_reproduction': raise PlanError('CAL_REPLAY: historical mode required')
    rules={r['line_id']:r for r in profile['commercial_line_rules']}
    rows={r['id']:r for r in request['direct_lines']}
    if len(rows)!=len(request['direct_lines']) or len(rules)!=len(profile['commercial_line_rules']) or set(rows)!=set(rules):
        raise PlanError('CAL_COVERAGE: exact historical line coverage required')
    if any(b['target_kind']!='commercial_field' or b['resource_ids'] for b in c['bindings']):
        raise PlanError('CAL_ADAPTER: only commercial-field bindings permitted')
    rates={}
    for b in c['bindings']:
        p=params[b['parameter_id']]
        if p['operation']!='commercial_rate' or b['target_id'] in rates:
            raise PlanError('CAL_RATE: unique, explicit commercial rate required')
        rates[b['target_id']]=format(CalibrationParameter.load(p).multiplier,'f')
    if set(rates)!={'indirect_rate','finance_rate','profit_rate','commission_rate','vat'}:
        raise PlanError('CAL_COVERAGE: five historical commercial rates required')
    commercial={**rates,'commercial_model':'historical_additive','indirect_fixed':'0','finance_fixed':'0',
                'risk_fixed':'0','profit_mode':'markup','commission_basis':'profit_internal'}
    def number(value,field):
        if not isinstance(value,str): raise PlanError('Decimal strings required: '+field)
        return Decimal(value)
    def money(value): return str(value.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
    lines=[(rules[key],Decimal(rows[key]['direct'])) for key in sorted(rows)]
    line_profit_rates={}
    for key, rule in rules.items():
        param=params[rule['profit_rate_parameter_id']]
        if param['operation']!='commercial_rate':raise PlanError('CAL_RATE: line profit must reference a commercial rate')
        line_profit_rates[key]=format(CalibrationParameter.load(param).multiplier,'f')
    # Freeze the arithmetic context actually used by the archived commercial core.
    with localcontext(Context(prec=28,rounding=ROUND_HALF_EVEN,Emin=-999,Emax=999)):
        profit_base=sum((amount for rule,amount in lines if rule['profit_eligible']),Decimal(0))
        if profit_base<=0:raise PlanError('CAL_COVERAGE: positive profit base required for aggregate replay')
        profit=sum((Decimal(rows[k]['direct'])*Decimal(line_profit_rates[k]) for k in rows if rules[k]['profit_eligible']),Decimal(0))
        commercial['profit_rate']=str(profit/profit_base)
        totals=calculate(lines,commercial,number,money,PlanError)
        comparisons=[]
        for key in sorted(rows):
            if Decimal(rows[key]['direct'])==0:
                model_net='0.00'
            else:
                line=calculate([(rules[key],Decimal(rows[key]['direct']))],{**commercial,'profit_rate':line_profit_rates[key]},number,money,PlanError)
                model_net=line['sale_net']
            difference=Decimal(model_net)-Decimal(rows[key]['reference_sale_net'])
            comparisons.append({'id':key,'direct':rows[key]['direct'],
                'source_sale_net':rows[key]['reference_sale_net'],'model_sale_net':model_net,
                'difference':money(difference),
                'error_pct':str(difference/Decimal(rows[key]['reference_sale_net'])*100) if Decimal(rows[key]['reference_sale_net']) else None})
    result={'algorithm':'historical-profile-adapter-1.0.0','status':'HISTORICAL_REPRODUCTION_ONLY',
        'input_sha256':digest(request),'profile_sha256':c['profile_sha256'],
        'profile_version':profile['version'],'commercial_parameters':rates,
        'line_profit_rates':line_profit_rates,'aggregate_profit_rate':commercial['profit_rate'],'totals':totals,
        'line_comparison':comparisons,'emit_allowed':False,
        'precision_status':'UNVALIDATED_FOR_NEW_PROJECTS','limitations':profile['limitations']}
    return {**result,'result_sha256':digest(result)}
