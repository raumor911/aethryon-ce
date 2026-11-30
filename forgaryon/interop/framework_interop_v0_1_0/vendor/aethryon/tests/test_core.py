import copy
import json
import os
import subprocess
import sys
import unittest
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path
from aethryon import calculate, run, canonical

ROOT=Path(__file__).resolve().parents[1]


def calc(op,**kw):
    result=calculate(op,kw)
    if result['status']!='calculated': raise AssertionError(result)
    return result['value']


def tess(**overrides):
    args=dict(transition=6,D_score=100,Q=100,I=100,R=100,S=100,O=100,
              direct_count=3,primary_independent=3,mandatory_present=True,
              critical_contradiction=False,current_evidence=True,scope_declared=True)
    args.update(overrides)
    return calc('tessaryon',**args)


class Mathematics(unittest.TestCase):
    def test_sas_published_maximum(self):
        v=calc('sas',sqs=10,oryon_level=3,momentum_real=2,nox=0,transmission=2)
        self.assertEqual(v['sas'],'20')
        self.assertEqual(v['attention_priority'],'prioridad_critica')
        self.assertFalse(v['external_action_authorized'])

    def test_sas_published_opaque(self):
        v=calc('sas',sqs=10,oryon_level=3,momentum_real=2,nox=1,transmission=2)
        self.assertEqual(v['sas'],'15');self.assertTrue(v['critical_opacity'])

    def test_sas_symmetry(self):
        kwargs=dict(sqs=8,oryon_level=4,nox='.6',transmission='1.5')
        a=calc('sas',momentum_real=2,**kwargs);b=calc('sas',momentum_real=-2,**kwargs)
        self.assertEqual(a['sas'],b['sas'])
        self.assertEqual(Decimal(a['momentum_reliable']),-Decimal(b['momentum_reliable']))

    def test_bands_before_rounding(self):
        for score,band in [('3','observar'),('3.05','monitorear'),('6','monitorear'),('6.001','investigar'),('9','investigar'),('9.001','priorizar'),('13','priorizar'),('13.001','prioridad_critica')]:
            # For this configuration, SAS = 2*SQS.
            sqs=str(Decimal(score)/2)
            self.assertEqual(calc('sas',sqs=sqs,oryon_level=3,momentum_real=2,nox=0,transmission=2)['attention_priority'],band)

    def test_zero_is_observed(self):
        self.assertEqual(calc('sas',sqs=0,oryon_level=1,momentum_real=0,nox=0,transmission='.5')['sas'],'0')

    def test_unknown_not_zero(self):
        self.assertEqual(calculate('sas',dict(sqs=10,oryon_level=3,momentum_real=None,nox=0,transmission=2))['status'],'unknown')

    def test_sqs_nox(self):
        self.assertEqual(calc('sqs',components=[2,2,1,2,2,1]),'10')
        self.assertEqual(calc('nox',components=[2,2,2,2,2]),'1')
        with self.assertRaises(ValueError): calc('sqs',components=[2,2,2,2,1,1])

    def test_all_momentum_bins(self):
        for raw in range(-9,10):
            if raw==0: args=[0,0,0,0,1]
            else:
                n=abs(raw);r=min(3,n);rest=n-r
                i=min(2,rest);rest-=i;p=min(2,rest);rest-=p
                args=[1 if raw>0 else -1,i,p,rest,r]
            v=calc('momentum',**dict(zip(['direction','intensity','persistence','convergence','relevance'],args)))
            expected=2 if raw>=7 else 1 if raw>=3 else 0 if raw>=-2 else -1 if raw>=-6 else -2
            self.assertEqual(v['raw'],raw);self.assertEqual(v['real'],expected)

    def test_invalid_domains(self):
        for value in ['NaN','Infinity','-1','10.01',True,1.0]:
            with self.subTest(value=value),self.assertRaises((ValueError,ArithmeticError)):
                calc('sas',sqs=value,oryon_level=3,momentum_real=2,nox=0,transmission=2)
        with self.assertRaises(ValueError): calc('momentum',direction=1,intensity='.5',persistence=0,convergence=0,relevance=1)

    def test_tess_all_gates(self):
        self.assertEqual(tess()['gate'],'pass')
        for kw in [dict(mandatory_present=False),dict(primary_independent=1),dict(critical_contradiction=True),dict(current_evidence=False),dict(scope_declared=False),dict(Q=69),dict(I=49),dict(O=69)]:
            with self.subTest(kw=kw): self.assertEqual(tess(**kw)['gate'],'fail')

    def test_tess_mandatory_cap(self):
        self.assertEqual(tess(mandatory_present=False)['PT'],'25')

    def test_tess_direct_discount(self):
        for n,g in [(0,'40'),(1,'65'),(2,'85'),(3,'100')]:
            self.assertEqual(tess(direct_count=n)['PT'],g)

    def test_chain_stops_first_gap(self):
        v=calc('chain',transitions=['pass','fail']+['pass']*6)
        self.assertEqual(v['operating_state'],'E2');self.assertEqual(v['ICC'],'12.5')
        self.assertTrue(v['apparent_jump'])
        self.assertEqual(calc('chain',transitions=['pass']*8)['operating_state'],'E9')

    def test_nex_no_compensation(self):
        c=dict.fromkeys('SPVAMOER',100)
        v=calc('nexaryon',ipp_components=c,gates=['pass']*7+['fail'])
        self.assertEqual(v['IPP'],'100');self.assertFalse(v['advance_supported'])

    def test_weight_registry_endpoints(self):
        from aethryon.mathcore import WEIGHTS
        for name,(keys,weights,scale) in WEIGHTS.items():
            self.assertEqual(sum(map(Decimal,weights.split())),1)
            self.assertEqual(calc('index',name=name,components=dict.fromkeys(keys.split(),0))['value'] if name=='CFS' else calc('index',name=name,components=dict.fromkeys(keys.split(),0)),'0')

    def test_cfs_golden_and_partial(self):
        c=dict(zip('CAPEX FIN CON BUD MA FDI PER'.split(),['.8','.65','.9','.7','.3','.75','.6']))
        self.assertEqual(calc('index',name='CFS',components=c)['value'],'70.75')
        for k in ['MA','FDI','PER']: c[k]=None
        v=calc('index',name='CFS',components=c)
        self.assertEqual(v['coverage'],4);self.assertTrue(v['renormalized'])
        c['BUD']=None
        self.assertEqual(calculate('index',dict(name='CFS',components=c))['status'],'unknown')

    def test_other_kerythion_published(self):
        cci=calc('index',name='CCI',components=dict(zip('CTRL CRIT BAR POS SCAR NONREP'.split(),['.85','.9','.75','.8','.7','.6'])))
        vce=calc('index',name='VCE',components=dict(zip('ROIC FCF MARGIN PRICING BALANCE REINVEST'.split(),['.75','.7','.65','.8','.6','.7'])))
        self.assertEqual(cci,'79.25');self.assertEqual(vce,'70.25')
        k=calc('kqs',cfs='70.75',cci=cci,vce=vce,tci=65)
        self.assertTrue(Decimal('71') < Decimal(k['value']) < Decimal('73'))
        self.assertTrue(calc('kqs',cfs=0,cci=100,vce=100,tci=100)['critical_component'])

    def test_recency_half_life(self):
        self.assertEqual(Decimal(calc('recency',age_months=24,half_life=24)),50)
        with self.assertRaises(ValueError): calc('recency',age_months=-1,half_life=24)

    def test_alignment_identity_and_disjoint(self):
        self.assertEqual(calc('alignment',observed=['.5','.5'],required=['.5','.5'])['CAI'],'1')
        v=Decimal(calc('alignment',observed=[1,0],required=[0,1])['CAI'])
        self.assertLess(abs(v),Decimal('1e-48'))
        with self.assertRaises(ValueError): calc('alignment',observed=['.4','.4'],required=[1,0])

    def test_elytherion_zero_bottleneck(self):
        kw=dict(weights=['.5','.5'],centrality=[1,1],substitution_difficulty=[1,1],CAI=1,dependencies=1,persistence=1,efficiency=1,nox=0,opacity_lambda='.5')
        self.assertEqual(calc('elytherion',readiness_values=[1,1],**kw)['ECI'],'100')
        v=calc('elytherion',readiness_values=[1,0],**kw)
        self.assertEqual(v['ECI'],'0');self.assertIsNone(v['POC'])

    def test_readiness_etr(self):
        self.assertEqual(calc('readiness',stock=200,required=100),'1')
        self.assertEqual(calc('etr',routes=[[12,24],[20,30]]),'24')
        with self.assertRaises(ValueError):calc('readiness',stock=1,required=0)

    def test_isc_penalty_floor(self):
        c=dict.fromkeys('STI SNA AICP SVC SCTA CCON'.split(),0)
        self.assertEqual(calc('isc',components=c,contradiction='.2',ambiguity='.1',promise='.1'),'0')

    def test_fic_golden_correct_unrounded(self):
        c=dict(zip('C R U A D'.split(),['.9','.85','.88','.82','.9']))
        self.assertEqual(calc('index',name='FIC_PRE_CE',components=c),'0.87')
        # Published example rounds .8175 to .818; retain .8175.
        self.assertEqual(calc('fic_post',pre='.87',empirical='.72',empirical_weight='.35',clickbait=0),'0.8175')
        self.assertEqual(calc('tyche_effective',tyche='.9',fic='.4',eta='.3'),'0.522')

    def test_gaussian_and_blend(self):
        self.assertEqual(calc('gaussian',x='.45',center='.45',sigma='.1'),'1')
        self.assertEqual(calc('blend',prior=1,observed=0,prior_weight='.7'),'0.7')

    def test_cash_flow_golden(self):
        self.assertEqual(calc('cash_flow',revenue=140,contribution_margin='.4',fixed_opex=10,variable_opex=0,tax='.25',working_capital=3,maintenance_capex=12,growth_capex=0,subsidies=0)['FCF'],'19.5')

    def test_evsi_golden(self):
        v=calc('evsi',prior=['.55','.45'],payoffs=[[30,-25],[0,0]],likelihoods=[['.8','.2'],['.2','.8']],information_cost=1,delay_cost='.5')
        self.assertEqual(v,{'EU_now':'5.25','EU_after':'10.95','EVSI':'4.2'})

    def test_es_fractional_tail(self):
        self.assertEqual(calc('expected_shortfall',losses=[10,2,0],probabilities=['.03','.07','.90'],alpha='.95'),'6.8')

    def test_credit_golden(self):
        v=calc('credit',pd='.06',lgd='.45',ead=10000,yield_net='.13',fees=0,illiquidity_premium='.03')
        self.assertEqual(v,{'EL':'270','expected_return':'0.0652'})

    def test_lsr_and_mcv(self):
        self.assertEqual(calc('lsr',liquid_resources=125,stressed_outflows=100),'1.25')
        self.assertEqual(calc('mcv',utility_after=67,utility_before=0,funded_increment=1000),'0.067')

    def test_binary_scores_perfect(self):
        v=calc('binary_scores',probabilities=[0,1],outcomes=[0,1])
        self.assertEqual(v['Brier'],'0');self.assertGreater(Decimal(v['LogLoss']),0)

    def test_decimal_context_isolation(self):
        before=getcontext().prec
        try:
            getcontext().prec=6
            a=calc('kqs',cfs='70.75',cci='79.75',vce='70.25',tci=65)
            getcontext().prec=28
            self.assertEqual(a,calc('kqs',cfs='70.75',cci='79.75',vce='70.25',tci=65))
        finally:getcontext().prec=before


class Tactical(unittest.TestCase):
    def args(self):return dict(quantity=2,entry=50,stop_exit=48,target_exit=55,commission='.0025',vat='.16',fixed_buy=0,fixed_sell=0)

    def test_document_example_against_fraction_oracle(self):
        v=calc('trade',**self.args())
        self.assertEqual(v['debit'],'100.29');self.assertEqual(v['loss'],'4.5684');self.assertEqual(v['gain'],'9.391')
        loss=2*(Fraction(50)*Fraction(10029,10000)-Fraction(48)*Fraction(9971,10000))
        self.assertEqual(Fraction(v['loss']),loss)

    def test_size_published(self):
        args=self.args();args.pop('quantity')
        v=calc('size',cash=500,equity=500,risk_budget=5,reserve=100,concentration_limit='.25',existing_value=0,adv20=1000000,liquidity_fraction='.001',**args)
        self.assertEqual(v['q'],2);self.assertFalse(v['external_action_authorized'])
        v=calc('size',cash=500,equity=500,risk_budget=1,reserve=100,concentration_limit='.25',existing_value=0,adv20=1000000,liquidity_fraction='.001',**args)
        self.assertEqual(v['status'],'WAIT')

    def test_fixed_cost_cannot_exceed_risk(self):
        args=self.args();args.pop('quantity');args['fixed_buy']=5
        v=calc('size',cash=500,equity=500,risk_budget=5,reserve=0,concentration_limit=1,existing_value=0,adv20=1000000,liquidity_fraction='.001',**args)
        self.assertEqual(v['q'],0)

    def test_gap_stress_worse(self):
        a=self.args();base=calc('trade',**a);a['stop_exit']=45
        self.assertGreater(Decimal(calc('trade',**a)['loss']),Decimal(base['loss']))

    def test_regime_requires_220(self):
        self.assertEqual(calc('regime',closes=list(range(1,201)))['regime'],'UNKNOWN')
        self.assertEqual(calc('regime',closes=list(range(1,221)))['regime'],'BULL')
        self.assertEqual(calc('regime',closes=list(range(220,0,-1)))['regime'],'DEFENSIVE')

    def test_breakout_excludes_current_high(self):
        cs=[10]*49+[12];hs=[11]*49+[13];vs=[100]*49+[130]
        self.assertTrue(calc('breakout',closes=cs,highs=hs,volumes=vs)['signal'])


class Runtime(unittest.TestCase):
    def job(self):return json.loads((ROOT/'examples/control.json').read_text())

    def test_repeated_identical_bytes(self):
        j=self.job();outputs={canonical(run(j)) for _ in range(5)}
        self.assertEqual(len(outputs),1)

    def test_cutoff_dispute_missing_dates(self):
        j=self.job();e=j['evidence'][0]
        e['publication_date']='2026-10-29T00:00:00Z'
        self.assertEqual(run(j)['results'][0]['status'],'EXCLUDED_AFTER_CUTOFF')
        e['publication_date']='2026-10-01T00:00:00Z';e['status']='disputed'
        self.assertEqual(run(j)['results'][0]['status'],'BLOCKED_CONTRADICTION')
        del e['available_at']
        self.assertEqual(run(j)['results'][0]['status'],'WAITING_DATA')

    def test_missing_reference(self):
        j=self.job();j['tasks'][0]['evidence_ids']=['missing']
        with self.assertRaises(ValueError):run(j)

    def test_input_change_changes_hash(self):
        j=self.job();a=run(j);j['tasks'][0]['args']['sqs']=9
        self.assertNotEqual(a['input_sha256'],run(j)['input_sha256'])

    def test_reordered_keys_same_hash(self):
        j=self.job();self.assertEqual(run(j),run(dict(reversed(list(j.items())))))

    def test_manifest_mismatch(self):
        j=self.job();j['source_manifest_sha256']='wrong'
        with self.assertRaises(ValueError):run(j)

    def test_branch_failure_does_not_stop_other_branch(self):
        j=self.job();j['tasks'][0]['args']['oryon_level']=9
        v=run(j)['results'];self.assertEqual(v[0]['status'],'BLOCKED_CALCULATION')
        self.assertEqual(v[1]['status'],'calculated')

    def test_hashseed_subprocess(self):
        outputs=[]
        for seed in ['1','99']:
            env=dict(os.environ,PYTHONHASHSEED=seed)
            outputs.append(subprocess.check_output([sys.executable,'-m','aethryon','examples/control.json'],cwd=ROOT,env=env))
        self.assertEqual(*outputs)

    def test_cli_rejects_duplicate_and_float(self):
        from aethryon.__main__ import unique_pairs, forbidden_float
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=unique_pairs)
        with self.assertRaises(ValueError):json.loads('{"a":0.1}',parse_float=forbidden_float)


if __name__=='__main__':unittest.main()
