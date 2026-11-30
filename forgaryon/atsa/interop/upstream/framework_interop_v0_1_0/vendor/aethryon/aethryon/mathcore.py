"""Frozen mathematical definitions; see COVERAGE.md for source and domain decisions."""
from decimal import Decimal as D

ZERO, ONE = D(0), D(1)


def number(x, lo=None, hi=None):
    if isinstance(x, (bool, float)):
        raise ValueError('Use decimal strings or integers, never binary float/bool')
    v = D(x)
    if not v.is_finite() or (lo is not None and v < D(lo)) or (hi is not None and v > D(hi)):
        raise ValueError('Value outside domain: ' + str(x))
    return v


def integer(x, lo, hi):
    v = number(x, lo, hi)
    if v != v.to_integral_value():
        raise ValueError('Integer required')
    return int(v)


def vector(xs, n=None, lo=0, hi=1):
    if not xs or (n is not None and len(xs) != n):
        raise ValueError('Invalid vector length')
    return [number(x, lo, hi) for x in xs]


def weighted(xs, weights, scale=1):
    vs = vector(xs, len(weights), 0, scale)
    return sum((v * D(w) for v, w in zip(vs, weights)), ZERO)


def distribution(xs):
    vs = vector(xs)
    if sum(vs) != ONE:
        raise ValueError('Distribution must sum exactly to 1')
    return vs


def geom(xs, weights):
    vs, ws = vector(xs), distribution(weights)
    if len(vs) != len(ws):
        raise ValueError('Weight length mismatch')
    if any(v == 0 and w > 0 for v, w in zip(vs, ws)):
        return ZERO
    return sum((v.ln()*w for v, w in zip(vs, ws) if w > 0), ZERO).exp()


def sqs(components):
    caps = [2, 2, 1, 2, 2, 1]
    if len(components) != 6:
        raise ValueError('SQS requires six components')
    return sum((number(x, 0, cap) for x, cap in zip(components, caps)), ZERO)


def nox(components):
    return sum(vector(components, 5, 0, 2))/10


def momentum(direction, intensity, persistence, convergence, relevance):
    d = integer(direction, -1, 1)
    raw = d * (integer(intensity, 0, 2) + integer(persistence, 0, 2)
               + integer(convergence, 0, 2) + integer(relevance, 1, 3))
    real = 2 if raw >= 7 else 1 if raw >= 3 else 0 if raw >= -2 else -1 if raw >= -6 else -2
    return {'raw': raw, 'real': real, 'visual': real + 3}


def sas(sqs, oryon_level, momentum_real, nox, transmission):
    s, n = number(sqs, 0, 10), number(nox, 0, 1)
    m = integer(momentum_real, -2, 2)
    level = integer(oryon_level, 1, 5)
    t = number(transmission)
    if t not in map(D, ['0.5', '1', '1.5', '2']):
        raise ValueError('T must be .5, 1, 1.5 or 2')
    avi = [2, 4, 5, 5, 3][level-1]
    reliable = D(m)*(1-n*D('.5'))
    score = (s/10)*avi*(1+abs(reliable)/2)*t
    band = next(label for top, label in [(3,'observar'),(6,'monitorear'),(9,'investigar'),(13,'priorizar'),(20,'prioridad_critica')] if score <= top)
    return {'sas': score, 'attention_priority': band, 'avi': avi,
            'momentum_reliable': reliable, 'critical_opacity': n > D('.80'),
            'evidence_sufficiency': None, 'external_action_authorized': False}


WEIGHTS = {
 'EH': ('F Q I R B', '.35 .20 .15 .15 .15', 100),
 'PS': ('U C A P D R', '.25 .20 .15 .15 .15 .10', 100),
 'PC_BASE': ('V E F D R C', '.30 .20 .15 .15 .10 .10', 100),
 'IPP': ('S P V A M O E R', '.15 .15 .15 .15 .15 .10 .10 .05', 100),
 'CFS': ('CAPEX FIN CON BUD MA FDI PER', '.20 .15 .20 .15 .10 .10 .10', 1),
 'CCI': ('CTRL CRIT BAR POS SCAR NONREP', '.25 .20 .20 .15 .10 .10', 1),
 'CTRL': ('property contracts permits access', '.35 .25 .20 .20', 1),
 'VCE': ('ROIC FCF MARGIN PRICING BALANCE REINVEST', '.20 .20 .15 .15 .15 .15', 1),
 'TCI': ('WINDOW CATALYST ASYM LIQOPT STAGE REVERS', '.25 .20 .20 .15 .10 .10', 1),
 'PFS': ('DIV GAP LIQ CONC GEO FACTOR TAX', '.25 .20 .15 .15 .10 .10 .05', 1),
 'ISC': ('STI SNA AICP SVC SCTA CCON', '.25 .20 .20 .15 .10 .10', 1),
 'FIC_PRE_GENERAL': ('C R U A D', '.26 .24 .18 .18 .14', 1),
 'FIC_PRE_CE': ('C R U A D', '.28 .24 .18 .18 .12', 1),
 'FIC_SIX': ('C R U A D E', '.22 .20 .16 .16 .10 .16', 1),
 'CURIOSITY': ('Q G S', '.40 .35 .25', 1),
 'RELEVANCE': ('P T I', '.45 .30 .25', 1),
 'USEFULNESS': ('V K X', '.40 .35 .25', 1),
 'ATTENTION': ('H N M F', '.35 .30 .20 .15', 1),
 'EMPIRICAL': ('ER VR SR RR', '.35 .25 .25 .15', 1),
 'CLICKBAIT': ('B M X', '.50 .30 .20', 1),
 'ISC_OBSERVED': ('Qc Ma Cs Iq', '.35 .25 .20 .20', 1),
}


def index(name, components):
    keys, weights, scale = WEIGHTS[name]
    keys, weights = keys.split(), weights.split()
    if set(components) != set(keys):
        raise ValueError('Expected component keys: ' + ' '.join(keys))
    available = [k for k in keys if components[k] is not None]
    if name == 'CFS':
        # The only published exception permitting partial coverage.
        if len(available) < 4:
            return {'value': None, 'coverage': len(available), 'status': 'unknown'}
        ws = dict(zip(keys, map(D, weights)))
        result = 100*sum((number(components[k],0,1)*ws[k] for k in available),ZERO)/sum(ws[k] for k in available)
        return {'value': result, 'coverage': len(available), 'renormalized': len(available)<7}
    return weighted([components[k] for k in keys],weights,scale)*(100 if name in {'CCI','VCE','TCI','PFS'} else 1)


def kqs(cfs, cci, vce, tci):
    vs = vector([cfs,cci,vce,tci],4,0,100)
    return {'value':100*geom([max(v/100,D('.01')) for v in vs],['.2','.3','.3','.2']),
            'critical_component':any(v<25 for v in vs), 'is_probability':False}


def recency(age_months, half_life):
    a,h = number(age_months,0),number(half_life)
    if h<=0: raise ValueError('Half-life must be positive')
    return 100*((-a/h)*D(2).ln()).exp()


TESS_CAPS = [25,30,25,35,30,25,35,30]


def tessaryon(transition, D_score, Q, I, R, S, O, direct_count,
              primary_independent, mandatory_present, critical_contradiction,
              current_evidence, scope_declared):
    t = integer(transition,1,8)
    vs = vector([D_score,Q,I,R,S,O],6,0,100)
    for flag in [mandatory_present,critical_contradiction,current_evidence,scope_declared]:
        if type(flag) is not bool: raise ValueError('Boolean gate required')
    count = integer(direct_count,0,1000000)
    primary = integer(primary_independent,0,1000000)
    gate = [D('.40'),D('.65'),D('.85'),ONE][min(count,3)]
    base = weighted(vs,['.25','.15','.15','.10','.20','.15'],100)
    pt = base*gate
    if not mandatory_present: pt=min(pt,D(TESS_CAPS[t-1]))
    conditions = {'pt':pt>=75,'quality':vs[1]>=70,'independence':vs[2]>=50,
                  'outcome':vs[5]>=70,'mandatory':mandatory_present,'primary_sources':primary>=2,
                  'no_critical_contradiction':not critical_contradiction,
                  'current':current_evidence,'scope':scope_declared}
    return {'base':base,'G':gate,'PT':pt,'certainty':sum(vs[1:4])/3,
            'gate':'pass' if all(conditions.values()) else 'fail','conditions':conditions}


def chain(transitions):
    if len(transitions)!=8: raise ValueError('T1 through T8 required')
    if any(x not in {'pass','fail','pending'} for x in transitions): raise ValueError('Invalid gate')
    prefix=0
    for x in transitions:
        if x!='pass': break
        prefix+=1
    return {'consecutive_passed':prefix,'ICC':D(prefix)*100/8,
            'operating_state':'E'+str(prefix+1),
            'bottleneck':None if prefix==8 else 'T'+str(prefix+1),
            'apparent_jump':any(x=='pass' for x in transitions[prefix+1:])}


def nexaryon(ipp_components, gates):
    if len(gates)!=8 or any(g not in {'pass','fail','pending'} for g in gates):
        raise ValueError('Eight explicit G1-G8 gate states required')
    return {'IPP':index('IPP',ipp_components),'advance_supported':all(g=='pass' for g in gates),
            'first_unpassed':next((i+1 for i,g in enumerate(gates) if g!='pass'),None),
            'external_action_authorized':False}


def pc(components, G):
    return index('PC_BASE',components)*number(G,0,1)


def readiness(stock, required):
    k,req=number(stock,0),number(required)
    if req<=0: raise ValueError('Required capacity must be positive')
    return min(ONE,k/req)


def alignment(observed, required):
    p,q=distribution(observed),distribution(required)
    if len(p)!=len(q): raise ValueError('Distribution length mismatch')
    # JSD in bits: equivalent to natural-log JSD / ln(2).
    js=ZERO
    for a,b in zip(p,q):
        m=(a+b)/2
        if a: js+=a*(a/m).ln()/2
        if b: js+=b*(b/m).ln()/2
    js/=D(2).ln()
    return {'JSD_normalized':js,'CAI':ONE-js,'convention':'JSD divided by ln(2)'}


def elytherion(readiness_values, weights, centrality, substitution_difficulty,
               CAI, dependencies, persistence, efficiency, nox, opacity_lambda):
    r,w=vector(readiness_values),distribution(weights)
    d,s=vector(centrality,len(r)),vector(substitution_difficulty,len(r))
    if len(w)!=len(r): raise ValueError('Weight length mismatch')
    cai,dep,per,eff,n,lam=vector([CAI,dependencies,persistence,efficiency,nox,opacity_lambda],6)
    cr=geom(r,w)
    terms=[wi*(1-ri)*di*si for wi,ri,di,si in zip(w,r,d,s)]
    dbf=max(terms)
    return {'CR':cr,'DBF':dbf,'bottleneck_indices':[i for i,x in enumerate(terms) if x==dbf],
            'ECI':100*cr*cai*dep*per*eff*(1-lam*n)*(1-dbf),'POC':None,
            'is_probability':False}


def etr(routes):
    if not routes or any(not r for r in routes): raise ValueError('Nonempty routes required')
    return min(max(vector(route,lo=0,hi=None)) for route in routes)


def capacity_rate(flow, efficiency, stock, depreciation, leakage, cross_terms):
    # Cross-terms are beta_ji * K_j, already expressed in stock/time units.
    f,e,k,d,l=number(flow,0),number(efficiency,0,1),number(stock,0),number(depreciation,0),number(leakage,0)
    return e*f+sum((number(x) for x in cross_terms),ZERO)-d*k-l


def gaussian(x, center, sigma):
    x,c,s=number(x),number(center),number(sigma)
    if s<=0: raise ValueError('sigma must be positive')
    return (-(x-c)**2/(2*s*s)).exp()


def isc(components, contradiction, ambiguity, promise):
    penalties=[number(contradiction,0,'.20'),number(ambiguity,0,'.10'),number(promise,0,'.10')]
    return max(ZERO,index('ISC',components)-sum(penalties))


def blend(prior, observed, prior_weight):
    p,o,w=vector([prior,observed,prior_weight],3)
    return w*p+(1-w)*o


def fic_post(pre, empirical, empirical_weight, clickbait):
    return blend(empirical,pre,empirical_weight)*(1-number(clickbait,0,1))


def isc_effect(value, ISC, kind):
    v,i=vector([value,ISC],2)
    if kind=='FIC': return v*(D('.60')+D('.40')*i)
    if kind=='CIV': return v*(D('.50')+D('.50')*i)
    raise ValueError('kind must be FIC or CIV')


def smoothed_rate(interactions, reach, historical_mean, prior_strength):
    i,a,mu,lam=number(interactions,0),number(reach,0),number(historical_mean,0,1),number(prior_strength,0)
    if a+lam==0: raise ValueError('Zero denominator')
    # Multiple interactions per person may yield >1: return raw rate, no silent clipping.
    return (i+lam*mu)/(a+lam)


def vic(fic,civ):
    return geom([fic,civ],['.55','.45'])


def tyche_effective(tyche, fic, eta):
    t,f,e=vector([tyche,fic,eta],3)
    return t*(e+(1-e)*f)


def cash_flow(revenue, contribution_margin, fixed_opex, variable_opex, tax,
              working_capital, maintenance_capex, growth_capex, subsidies):
    rev,margin,fix,var,t,wc,mc,gc,sub=(number(revenue),number(contribution_margin,0,1),
        number(fixed_opex),number(variable_opex),number(tax,0,1),number(working_capital),
        number(maintenance_capex),number(growth_capex),number(subsidies))
    ebitda=rev*margin-fix-var
    return {'EBITDA':ebitda,'FCF':ebitda*(1-t)-wc-mc-gc+sub}


def valuation(flows, rates, terminal):
    fs,rs=vector(flows,lo=None,hi=None),vector(rates,len(flows),lo=None,hi=None)
    if any(r<=-1 for r in rs): raise ValueError('Discount rate must exceed -1')
    return sum((f/(1+r)**t for t,(f,r) in enumerate(zip(fs,rs),1)),ZERO)+number(terminal)/(1+rs[-1])**len(fs)


def expected_shortfall(losses, probabilities, alpha):
    ls,ps=vector(losses,lo=None,hi=None),distribution(probabilities)
    a=number(alpha,0,1)
    if a==1 or len(ls)!=len(ps): raise ValueError('Invalid tail/vector')
    remaining=1-a
    total=ZERO
    for loss,p in sorted(zip(ls,ps),reverse=True):
        take=min(remaining,p)
        total+=take*loss
        remaining-=take
        if remaining==0: break
    return total/(1-a)


def evsi(prior, payoffs, likelihoods, information_cost, delay_cost):
    p=distribution(prior)
    if not payoffs: raise ValueError('Actions required')
    actions=[vector(row,len(p),lo=None,hi=None) for row in payoffs]
    # likelihoods[y][state]; each state column sums to 1.
    ls=[vector(row,len(p)) for row in likelihoods]
    if not ls or any(sum(row[i] for row in ls)!=1 for i in range(len(p))):
        raise ValueError('Likelihood columns must sum to 1')
    now=max(sum((pi*u for pi,u in zip(p,row)),ZERO) for row in actions)
    # Unnormalized joint expectation avoids dividing by a zero-probability signal.
    after=sum((max(sum((pi*li*u for pi,li,u in zip(p,signal,row)),ZERO) for row in actions) for signal in ls),ZERO)
    return {'EU_now':now,'EU_after':after,'EVSI':after-now-number(information_cost,0)-number(delay_cost,0)}


def credit(pd, lgd, ead, yield_net, fees, illiquidity_premium):
    p,l,y,fee,ill=vector([pd,lgd,yield_net,fees,illiquidity_premium],5)
    return {'EL':p*l*number(ead,0),'expected_return':(1-p)*y-p*l-fee-ill}


def lsr(liquid_resources, stressed_outflows):
    r,o=number(liquid_resources,0),number(stressed_outflows)
    if o<=0: raise ValueError('Positive stressed outflows required')
    return r/o


def mcv(utility_after, utility_before, funded_increment):
    d=number(funded_increment)
    if d<=0: raise ValueError('Positive funded increment required')
    return (number(utility_after)-number(utility_before))/d


def binary_scores(probabilities, outcomes):
    ps=vector(probabilities)
    if len(ps)!=len(outcomes): raise ValueError('Length mismatch')
    ys=[integer(y,0,1) for y in outcomes]
    eps=D('.000001')
    brier=sum((p-y)**2 for p,y in zip(ps,ys))/len(ps)
    pp=[min(1-eps,max(eps,p)) for p in ps]
    loss=-sum((y*p.ln()+(1-y)*(1-p).ln() for p,y in zip(pp,ys)),ZERO)/len(ps)
    return {'Brier':brier,'LogLoss':loss}

# Namespaced CI definitions; *_BASE intentionally excludes published gates/caps.
WEIGHTS.update({
 'ANANKE':('D C T I R V','.25 .20 .15 .15 .10 .15',100),
 'HEPHAESTUS_CE':('C I A P T G K','.20 .15 .15 .20 .10 .10 .10',100),
 'CI_TAS_BASE':('X_T S_T U_T F_T C_T V_T','.25 .15 .20 .10 .20 .10',100),
 'CI_PRI_BASE':('F_P S_P U_P C_P R_P E_P D_P','.15 .20 .15 .20 .15 .10 .05',100),
 'CI_EDS_BASE':('D_E Q_E I_E R_E B_E C_E','.25 .20 .15 .10 .15 .15',100),
 'CI_CFI':('F_C T_C L_C V_C B_C A_C N_C','.20 .15 .10 .15 .20 .15 .05',100),
 'CI_OTS':('W_O R_O P_O U_O S_O','.30 .20 .15 .20 .15',100),
 'CI_CIV_RAW':('D_V P_V A_V B_V F_V L_V','.25 .20 .15 .15 .15 .10',1),
 'CI_ETI_BASE':('G_T R_T U_T C_T I_T V_T','.20 .20 .15 .15 .15 .15',100),
 'CI_CLS':('I_L D_L J_L V_L H_L A_L','.20 .20 .15 .15 .15 .15',100),
 'CI_NFS_BASE':('O_N P_N C_N T_N S_N A_N U_N','.15 .20 .20 .10 .15 .15 .05',100),
 'CI_CTAAS':('M_A C_A F_A V_A R_A S_A K_A','.25 .20 .15 .15 .10 .10 .05',100),
 'CI_CRS_BASE':('P_R D_R T_R I_R Q_R R_R C_R','.20 .15 .15 .20 .15 .10 .05',100),
 'CI_OCS_BASE':('S_O C_O I_O P_O Q_O F_O L_O','.15 .15 .15 .15 .15 .15 .10',100),
 'CI_OS':('N_O I_O S_O D_O E_O U_O','.20 .25 .15 .15 .15 .10',100),
 'CI_CONFIDENCE':('Q_C I_C R_C S_C A_C V_C','.25 .20 .15 .20 .10 .10',100),
 'TLOI_BASE':('OI IR CE EA DV UA NF SF','.20 .18 .15 .12 .12 .10 .08 .05',100),
 'TYCHE_AR':('S_I R_A R_J R_G','.40 .25 .20 .15',100),
 'TYCHE_TS':('W_B T_R U_T S_C P_N','.30 .25 .20 .15 .10',100),
 'TYCHE_CR':('P_C T_C K_C S_C L_C','.30 .25 .20 .15 .10',100),
 'TYCHE_CA':('P_C A_C D_C F_C R_C','.30 .25 .20 .15 .10',100),
 'TYCHE_SV':('H_V J_V S_V D_V C_V M_V','.25 .20 .20 .15 .10 .10',100),
 'TYCHE_PC':('N_C K_M S_M R_T C_D','.30 .25 .20 .15 .10',100),
 'TYCHE_CONFIDENCE':('Q_D C_A T_R S_M A_F V_E','.25 .20 .20 .15 .10 .10',100),
})


def civ_fit(raw, target):
    v,t=vector([raw,target],2)
    return 100*(1-abs(v-t)/max(t,1-t))


def tyche(AR,TS,CR,CA,SV,FR,PC,nox,elytherion_score):
    vs=vector([AR,TS,CR,CA,SV,FR,PC],7,0,100)
    base=100*geom([v/100 for v in vs],['.22','.18','.17','.13','.12','.10','.08'])
    gates=[v>=threshold for v,threshold in zip(vs[:5],[55,50,60,50,55])]
    tei=base if all(gates) else min(base,D(64))
    n,e=number(nox,0,1),number(elytherion_score,0,100)
    return {'TEI_uncapped':base,'TEI':tei,'numeric_gates':gates,'NPE':tei*(1-n),
            'CARS':100*geom([tei/100,1-n,e/100],['.30','.25','.45']),
            'is_probability':False}


def frequency(exposures,k,optimum,saturation):
    f,k,opt,s=number(exposures,0),number(k,0),number(optimum,0),number(saturation,0)
    return 100*(1-(-k*f).exp())*(-s*max(ZERO,f-opt)).exp()


def dcri(IAS,TAS,PRI,EDS,OTS,OS,CIV_A,CFI,ETI,CLS,NFS,CTAAS,CRS,OCS,CI):
    values=vector([IAS,TAS,PRI,EDS,OTS,OS,CIV_A,CFI,ETI,CLS,NFS,CTAAS,CRS,OCS,CI],15,0,100)
    ia,ta,pr,ed,ot,os,cv,cf,et,cl,nf,ct,cr,oc,ci=[v/100 for v in values]
    ca=geom([ia,ta,pr,ed,ot,os],['.25','.25','.20','.10','.10','.10'])
    cq=geom([cv,cf,et,1-cl,nf,ct],['.20','.20','.15','.15','.20','.10'])
    operational=geom([cr,oc],['.55','.45'])
    score=100*geom([ca,cq,operational],['.40','.35','.25'])
    gates=[v>=D(th) for v,th in zip([ia,ta,pr,cf,ct,cr,oc],['.65','.55','.60','.60','.55','.60','.55'])]
    return {'CA':ca*100,'CQ':cq*100,'OR':operational*100,'DCRI':score,
            'DCRI_C':score*(D('.70')+D('.30')*ci),'numeric_gates':gates,
            'numeric_eligibility':all(gates),'certification':'not_assessed',
            'reason':'Requires qualitative gates and observed outcomes; no automatic certification'}


def execution_convergence(commercial_convergence, hephaestus, sensitivity):
    cv,h,lam=number(commercial_convergence,0,100),number(hephaestus,0,100),number(sensitivity,0,1)
    return cv*(1-lam*(1-h/100))


def resilience_impact(initial_impact, ananke, stabilization_time, decay):
    impact,a,t,k=number(initial_impact,0),number(ananke,0,100),number(stabilization_time,0),number(decay,0)
    adjusted=a*(-k*t).exp()
    return {'ANANKE_adjusted':adjusted,'impact_unadjusted':impact*(1-a/100)}
