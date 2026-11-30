import copy
from decimal import getcontext, ROUND_DOWN
import json
from pathlib import Path
import unittest

from forgaryon.calibration_engine import apply_calibration, validate_context, CalibrationParameter, decimal_string
from forgaryon.universal_engine import quantify
from forgaryon.historical_adapter import replay
from forgaryon._quantification_v1.core_engine import PlanError, load_json, digest, ContractValidator

ROOT=Path(__file__).resolve().parent.parent
def example(name='it'):return load_json((ROOT/'examples'/f'{name}_calibrated.json').read_text())
def seal(p):p['calibration_context']['profile_sha256']=digest(p['calibration_context']['profile']);return p
def historical():return load_json((ROOT/'examples/omar_replay_input.json').read_text())

class CalibrationTests(unittest.TestCase):
    def blocked(self,p,code=None):
        with self.assertRaises(PlanError) as cm: quantify(p)
        if code:self.assertIn(code,str(cm.exception))

    def test_four_domains_execute(self):
        for name in ('it','construction','modular','business'):
            with self.subTest(domain=name):
                result=quantify(example(name));self.assertEqual(result['primary_domain'],name)
                self.assertEqual(result['calibration']['validation_level'],'synthetic')
                self.assertFalse(result['actions_executed'])

    def test_productivity_inverse_not_direct(self):
        p=example();t,a=apply_calibration(p)
        v=next(v for v in t['variables'] if v['id']=='UX-HOURS')
        self.assertEqual(v['values'],{'optimistic':'10','base':'12.5','stress':'15'})
        self.assertEqual(a['changes'][0]['before']['base'],'10')

    def test_consumption_ratio(self):
        p=example('construction');t,a=apply_calibration(p)
        self.assertEqual(a['changes'][0]['after']['base'],'11')

    def test_financial_cost_changes_and_tasks_reconcile(self):
        p=example();r=quantify(p)
        p['calibration_context']['profile']['parameters'][0].update(calibrated_rate='10');seal(p)
        baseline=quantify(p)
        from decimal import Decimal
        self.assertGreater(Decimal(r['quantification']['scenarios']['base']['totals']['total_cost']),
                           Decimal(baseline['quantification']['scenarios']['base']['totals']['total_cost']))
        tasks=r['deployment_execution_plan']['tasks']
        self.assertEqual(sum(Decimal(t['financial_impact']['base']['total_cost']) for t in tasks),
                         Decimal(r['quantification']['scenarios']['base']['totals']['total_cost']))

    def test_input_immutable_and_no_double_application(self):
        p=example();before=copy.deepcopy(p)
        self.assertEqual(quantify(p),quantify(p));self.assertEqual(p,before)
        t,_=apply_calibration(p)
        with self.assertRaises((PlanError,KeyError)):apply_calibration(t)

    def test_sequential_parallel_identical(self):self.assertEqual(quantify(example(),True),quantify(example(),False))

    def test_ambient_decimal_context_does_not_change_results(self):
        from decimal import localcontext
        expected=quantify(example())
        with localcontext() as c:
            c.prec=3;c.rounding=ROUND_DOWN;c.Emax=9;c.Emin=-9
            self.assertEqual(expected,quantify(example()))
            self.assertEqual(replay(historical()),replay(historical()))

    def test_context_is_mandatory(self):
        p=example();p.pop('calibration_context');self.blocked(p)
    def test_scope_is_independent_plan_field(self):
        p=example();p['calibration_scope_id']='OTHER';self.blocked(p,'CAL_SCOPE')
    def test_domain_mismatch_in_schema(self):
        p=example();p['calibration_context']['domain']='modular';self.blocked(p)
    def test_profile_domain_mismatch(self):
        p=example();p['calibration_context']['profile']['domain']='modular';seal(p);self.blocked(p)
    def test_resource_outside_profile(self):
        p=example();p['calibration_context']['profile']['scope']['resource_rules'].pop();seal(p);self.blocked(p,'CAL_RESOURCE')
    def test_profile_hash_tampering(self):
        p=example();p['calibration_context']['profile']['version']='2.0.0';self.blocked(p,'CAL_HASH')
    def test_incomplete_profile(self):
        p=example();del p['calibration_context']['profile']['history'];self.blocked(p)
    def test_unknown_parameter_source(self):
        p=example();p['calibration_context']['profile']['parameters'][0]['historical_reference_ids']=['MISSING'];seal(p);self.blocked(p,'CAL_REFERENCE')
    def test_zero_productivity_is_rejected(self):
        p=example();p['calibration_context']['profile']['parameters'][0]['calibrated_rate']='0';seal(p);self.blocked(p,'CAL_RATE')
    def test_unit_mismatch(self):
        p=example();p['calibration_context']['profile']['parameters'][0]['input_unit']='m2';seal(p);self.blocked(p,'CAL_UNIT')
    def test_future_evidence(self):
        p=example();p['calibration_context']['profile']['history'][0]['available_at']='2027-01-01T00:00:00Z';seal(p);self.blocked(p,'CAL_LOOKAHEAD')
    def test_profile_expiry(self):
        p=example();p['evidence_cutoff']='2028-01-01T00:00:00Z';self.blocked(p,'CAL_VALIDITY')
    def test_fit_before_evidence(self):
        p=example();p['calibration_context']['profile']['created_at']='2026-10-28T10:00:00Z';seal(p);self.blocked(p)
    def test_duplicate_target(self):
        p=example();p['calibration_context']['bindings']*=2;self.blocked(p,'CAL_DOUBLE_APPLY')
    def test_unused_parameter(self):
        p=example();param=copy.deepcopy(p['calibration_context']['profile']['parameters'][0]);param['id']='UNUSED'
        p['calibration_context']['profile']['parameters'].append(param);seal(p);self.blocked(p,'CAL_COVERAGE')
    def test_shared_quantity_variable(self):
        p=example();n=next(n for n in p['nodes'] if n['kind']=='resource_use' and n['resource_id']=='BACKEND');n['quantity_variable_id']='UX-HOURS'
        self.blocked(p,'CAL_SHARED_TARGET')
    def test_assembly_multiplier_not_mutated(self):
        p=example();p['calibration_context']['bindings'][0].update(target_id='ONE',resource_ids=['UX']);self.blocked(p)
    def test_native_float_and_decimal_not_accepted(self):
        from decimal import Decimal
        for value in (1.2,Decimal('1.2'),float('nan')):
            p=example();p['calibration_context']['profile']['parameters'][0]['baseline_rate']=value;self.blocked(p)
    def test_json_duplicate_keys_and_nan(self):
        for text in ('{"a":1,"a":2}','{"a":NaN}','{"a":0.5}'):
            with self.assertRaises(PlanError):load_json(text)
    def test_no_silent_unity_parameter(self):
        p=example();p['calibration_context']['profile']['parameters']=[];seal(p);self.blocked(p)
    def test_synthetic_cannot_be_live(self):
        p=example();p['case_kind']='live';self.blocked(p,'CAL_CASE_KIND')
    def test_omar_cannot_be_live_estimate(self):
        p=example();p['case_kind']='live';c=p['calibration_context'];c['mode']='estimate';c['profile']['validation_level']='quote_replay';seal(p)
        self.blocked(p,'CAL_NOT_VALIDATED')
    def test_no_fake_sample_inflation(self):
        p=example();p['calibration_context']['profile']['fit']['independent_project_count']=10;seal(p);self.blocked(p,'CAL_SAMPLE')
    def test_train_validation_project_overlap(self):
        p=example();fit=p['calibration_context']['profile']['fit'];fit['validation_project_ids']=fit['training_project_ids'][:];seal(p);self.blocked(p,'CAL_LEAKAGE')

    def test_task_duration_requires_explicit_binding(self):
        p=example('modular');_,a=apply_calibration(p)
        self.assertEqual(a['changes'][0]['target'][0],'variable')
        p['calibration_context']['bindings'].append({'parameter_id':'P-01','target_kind':'task_duration','target_id':'ASSEMBLE','resource_ids':['ASSEMBLY']})
        t,a=apply_calibration(p);self.assertEqual(next(t['duration_hours'] for t in t['deployment_plan']['tasks'] if t['id']=='ASSEMBLE'),'30')

    def test_price_multiply(self):
        p=example();param=p['calibration_context']['profile']['parameters'][0]
        for k in ('baseline_rate','calibrated_rate','rate_unit'):param.pop(k)
        param.update(operation='multiply',input_unit='MXN',output_unit='MXN',factor='1.1')
        p['calibration_context']['bindings'][0]['target_id']='UX-PRICE';seal(p)
        t,a=apply_calibration(p);self.assertEqual(a['changes'][0]['after']['base'],'550')

    def test_approved_actual_cost_path_requires_external_trust(self):
        p=example();p['case_kind']='live';c=p['calibration_context'];c['mode']='estimate';profile=c['profile']
        profile['validation_level']='independent_cost_validation';profile['history'][0]['record_kind']='actual_cost'
        val=copy.deepcopy(profile['history'][0]);val.update(id='VALIDATION',independent_project_id='VALIDATION-PROJECT')
        profile['history'].append(val);profile['fit']['validation_project_ids']=['VALIDATION-PROJECT'];profile['fit']['independent_project_count']=2;seal(p)
        self.blocked(p,'CAL_TRUST')
        trust={'version':'TEST-FIXTURE-ONLY','approved_profile_sha256':[c['profile_sha256']],'minimum_validation_projects':1}
        r=quantify(p,trust_registry=trust);self.assertEqual(r['calibration']['validation_level'],'independent_cost_validation')
        trust['minimum_validation_projects']=2
        with self.assertRaises(PlanError):quantify(p,trust_registry=trust)

class HistoricalClientTests(unittest.TestCase):
    def test_original_total_and_per_line_errors(self):
        r=replay(historical());self.assertEqual(r['totals']['sale_total'],'162710.49')
        d={x['id']:x['difference'] for x in r['line_comparison']}
        self.assertEqual(d['H07'],'-0.01');self.assertEqual(d['H08'],'0.01')
        self.assertFalse(r['emit_allowed']);self.assertEqual(r['precision_status'],'UNVALIDATED_FOR_NEW_PROJECTS')
    @unittest.skip('El PDF original de la cotización histórica no se publica (datos de terceros); se verifica solo en el repo privado de origen.')
    def test_source_hash_matches_original_bytes(self):
        import hashlib
        p=historical()['calibration_context']['profile'];self.assertEqual(p['history'][0]['content_sha256'],hashlib.sha256((ROOT/'evidence/omar_original.pdf').read_bytes()).hexdigest())
    def test_historical_rate_not_hardcoded(self):
        p=historical();c=p['calibration_context'];c['profile']['parameters'][0]['numerator']='0';c['profile_sha256']=digest(c['profile'])
        self.assertNotEqual(replay(p)['totals']['sale_total'],'162710.49')
    def test_missing_line_rule(self):
        p=historical();c=p['calibration_context'];c['profile']['commercial_line_rules'].pop();c['profile_sha256']=digest(c['profile'])
        with self.assertRaises(PlanError):replay(p)
    def test_duplicate_commercial_binding(self):
        p=historical();p['calibration_context']['bindings'].append(p['calibration_context']['bindings'][0])
        with self.assertRaises(PlanError):replay(p)
    def test_no_productivity_inference(self):
        self.assertTrue(all(p['operation']=='commercial_rate' for p in historical()['calibration_context']['profile']['parameters']))
    def test_historical_decimal_context_is_isolated(self):
        from decimal import localcontext
        expected=replay(historical())
        with localcontext() as c:
            c.prec=4;c.rounding=ROUND_DOWN
            self.assertEqual(expected,replay(historical()))

if __name__=='__main__':unittest.main()
