import copy
from decimal import getcontext
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bridge.runtime import execute, dispatch, canonical, loads, worker, digest
from bridge.contracts import ROOT, contract

def fixture():
    job=loads((ROOT/'vendor/aethryon/examples/control.json').read_text())
    job['tasks']=job['tasks'][:1]
    job['tasks'][0]['args']['nox']='0.20'
    p=loads((ROOT/'vendor/forgaryon/compliance_examples/cafe_project.json').read_text())
    p.update(project_id='SYNTHETIC-AF-001',purpose='new_quote')
    p['commercial']['profit_rate']='0.40'
    dates={'fact_date':'2026-10-01T00:00:00Z','publication_date':'2026-10-01T00:00:00Z','available_at':'2026-10-01T00:00:00Z'}
    return {'schema_version':'1.0.0','policy_version':'AF-INTEROP-0.1.0',
            'run_id':'SYNTHETIC-AF-001-R1','revision':1,'previous_result_sha256':None,
            'project_id':p['project_id'],'case_kind':'synthetic','evidence_cutoff':job['evidence_cutoff'],
            'executor':{'provider':'synthetic_fixture','model':None,'model_version':None,'interface':'unittest','reasoning_mode':None},
            'aethryon_job':job,'sas_task_id':job['tasks'][0]['id'],'forgaryon_project':p,
            'forgaryon_evidence_timeline':[{'id':e['id'],**dates} for e in p['evidence']],
            'reviews':[{'dimension':d,'status':'pending','reason':'Synthetic fixture; semantic review not performed',
                        'reviewer':'test fixture','independence':'not_established'}
                        for d in ('causal','mathematical','empirical','strategic')],
            'gates':[{'id':g,'status':'pending','reason':'Synthetic fixture; not a live decision',
                      'affected_outputs':['final_quote'],'required_resolution':'Acquire and review actual evidence'}
                     for g in ('evidence_sufficiency','scope_integrity','technical_constraints')],
            'risk_reserve':{'mode':'preserve_native','items':[]}}

class BridgeTests(unittest.TestCase):
    def test_native_totals_unchanged(self):
        x=fixture();r=execute(x)
        self.assertEqual(r['forgaryon'],worker('forgaryon',x['forgaryon_project']))
        self.assertEqual(r['state'],'REVIEW')
        self.assertFalse(r['external_action_authorized'])
        self.assertEqual(r['report_handoff']['candidate'],'M10-A')
        self.assertFalse(r['report_handoff']['renderer_executed'])
    def test_nox_changes_review_not_money(self):
        x=fixture();base=execute(x);x['aethryon_job']['tasks'][0]['args']['nox']='1'
        r=execute(x)
        self.assertEqual(r['execution_plan']['review_depth'],'enhanced')
        self.assertEqual(r['forgaryon']['result']['totals'],base['forgaryon']['result']['totals'])
    def test_oryon_not_forgaryon_state(self):
        x=fixture();x['aethryon_job']['tasks'][0]['args']['oryon_level']=5
        self.assertEqual(execute(x)['forgaryon']['result']['state'],'E3')
    def test_missing_sas_component_not_zero(self):
        x=fixture();x['aethryon_job']['tasks'][0]['args']['momentum_real']=None
        r=execute(x);self.assertEqual(r['state'],'REVIEW')
        self.assertEqual(r['aethryon']['results'][0]['status'],'unknown')
    def test_gate_fail_blocks_budget(self):
        x=fixture();x['gates'][0]['status']='fail';r=execute(x)
        self.assertEqual(r['state'],'BLOCKED');self.assertIsNone(r['forgaryon'])
    def test_review_failure_blocks(self):
        x=fixture();x['reviews'][0]['status']='fail';self.assertEqual(execute(x)['state'],'BLOCKED')
    def test_disputed_aethryon(self):
        x=fixture();x['aethryon_job']['evidence'][0]['status']='disputed'
        self.assertEqual(execute(x)['state'],'BLOCKED')
    def test_future_aethryon_excluded(self):
        x=fixture();x['aethryon_job']['evidence'][0]['available_at']='2026-11-01T00:00:00Z'
        r=execute(x);self.assertEqual(r['state'],'REVIEW')
        self.assertEqual(r['aethryon']['results'][0]['status'],'EXCLUDED_AFTER_CUTOFF')
    def test_future_forgaryon_evidence(self):
        x=fixture();x['forgaryon_evidence_timeline'][0]['available_at']='2026-11-01T00:00:00Z'
        with self.assertRaises(ValueError):execute(x)
    def test_future_price(self):
        x=fixture();x['forgaryon_project']['prices'][0]['date']='2026-11-01'
        with self.assertRaises(ValueError):execute(x)
    def test_missing_timeline_stops_budget(self):
        x=fixture();x['forgaryon_evidence_timeline'][0]['fact_date']=None
        r=execute(x);self.assertEqual(r['state'],'WAITING_DATA');self.assertIsNone(r['forgaryon'])
    def test_missing_native_evidence_timeline(self):
        x=fixture();x['forgaryon_evidence_timeline'][0]['id']='OTHER'
        with self.assertRaises(ValueError):execute(x)
    def test_explicit_reserve_transferred_once(self):
        x=fixture();old=copy.deepcopy(x)
        x['risk_reserve']={'mode':'documented_items','items':[{'id':'R1','amount':'1000.25',
                           'evidence_ids':['SYNTH-1'],'reason':'Synthetic documented fixed amount'}]}
        r=execute(x);p=copy.deepcopy(old['forgaryon_project']);p['commercial']['risk_fixed']='1000.25'
        self.assertEqual(r['forgaryon'],worker('forgaryon',p))
        self.assertEqual(x['forgaryon_project'],old['forgaryon_project'])
    def test_reserve_double_count_rejected(self):
        x=fixture();item={'id':'R1','amount':'100','evidence_ids':['SYNTH-1'],'reason':'Synthetic'}
        x['risk_reserve']={'mode':'documented_items','items':[item,{**item,'id':'R2'}]}
        with self.assertRaises(ValueError):execute(x)
    def test_existing_reserve_cannot_be_added_again(self):
        x=fixture();x['forgaryon_project']['commercial']['risk_fixed']='10'
        x['risk_reserve']={'mode':'documented_items','items':[{'id':'R','amount':'1','evidence_ids':['SYNTH-1'],'reason':'Synthetic'}]}
        with self.assertRaises(ValueError):execute(x)
    def test_missing_price_blocks_native(self):
        x=fixture();x['forgaryon_project']['prices'][0]['amount']=None
        r=execute(x);self.assertEqual(r['state'],'BLOCKED');self.assertIsNone(r['forgaryon']['result']['totals'])
    def test_native_compliance_failure_cannot_be_bypassed(self):
        x=fixture();x['forgaryon_project']['regulatory_scope']['checks']=[
            {'rule_id':'LOCAL-CONSTRUCTION-PC','check_id':'any','status':'failed','evidence_id':'PDF1'}]
        r=execute(x);self.assertEqual(r['state'],'BLOCKED')
    def test_schema_downgrade_rejected(self):
        x=fixture();x['forgaryon_project']['schema_version']='2.2.0'
        with self.assertRaises(ValueError):execute(x)
    def test_markup_tampering_rejected(self):
        x=fixture();x['forgaryon_project']['commercial']['profit_rate']='0.20'
        with self.assertRaises(ValueError):execute(x)
    def test_unknown_fields_rejected(self):
        x=fixture();x['send_quote']=True
        with self.assertRaises(ValueError):execute(x)
    def test_duplicate_json_float_and_nan(self):
        for text in ('{"x":1,"x":2}','{"x":0.1}','{"x":NaN}'):
            with self.assertRaises(ValueError):loads(text)
        x=fixture();x['forgaryon_project']['budget']=100.1
        with self.assertRaises(ValueError):execute(x)
    def test_duplicate_reviews_and_missing_gates(self):
        x=fixture();x['reviews'][0]['dimension']='mathematical'
        with self.assertRaises(ValueError):execute(x)
        x=fixture();x['gates']=x['gates'][:1]
        with self.assertRaises(ValueError):execute(x)
    def test_revision_parent(self):
        x=fixture();x['revision']=2
        with self.assertRaises(ValueError):execute(x)
        x['previous_result_sha256']='a'*64
        self.assertEqual(execute(x)['revision'],2)
    def test_decimal_context_isolated(self):
        x=fixture();a=execute(x);old=getcontext().prec
        try:
            getcontext().prec=6;self.assertEqual(execute(x),a)
        finally:getcontext().prec=old
    def test_byte_reproducibility(self):
        x=fixture();self.assertEqual(canonical(execute(x)),canonical(execute(x)))
    def test_cross_process_reproducibility(self):
        import os
        code='from bridge.runtime import execute,loads,canonical;import sys;print(canonical(execute(loads(sys.stdin.read()))))'
        raw=canonical(fixture());outputs=[]
        for seed in ('1','41'):
            outputs.append(subprocess.check_output([sys.executable,'-c',code],input=raw,text=True,
                           cwd=str(ROOT),env={**os.environ,'PYTHONHASHSEED':seed}))
        self.assertEqual(outputs[0],outputs[1])
    def test_result_hash_and_schemas(self):
        r=execute(fixture());hash_value=r.pop('result_sha256');self.assertEqual(hash_value,digest(r))
        r['result_sha256']=hash_value;contract('interop-result.schema.json',r)
        contract('execution-plan.schema.json',r['execution_plan'])
    def test_tool_unknown_and_malformed(self):
        self.assertFalse(dispatch('shell',{})['ok'])
        self.assertFalse(dispatch('framework_interop_execute',{'request_json':'{}'})['ok'])
    def test_malformed_nested_payload_returns_error(self):
        for target in ('aethryon','forgaryon'):
            x=fixture()
            if target=='aethryon':x['aethryon_job']['tasks'][0]['args']='invalid'
            else:x['forgaryon_project']['commercial']=None
            r=dispatch('framework_interop_execute',{'request_json':canonical(x)})
            self.assertFalse(r['ok']);self.assertIsNone(r['result'])
    def test_nox_boundary_unrounded(self):
        x=fixture();x['aethryon_job']['tasks'][0]['args']['nox']='0.80'
        self.assertEqual(execute(x)['execution_plan']['review_depth'],'standard')
        x['aethryon_job']['tasks'][0]['args']['nox']='0.8000000000001'
        self.assertEqual(execute(x)['execution_plan']['review_depth'],'enhanced')
    def test_modified_dependency_rejected(self):
        from unittest.mock import patch
        from bridge.runtime import verify_install
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'bridge').mkdir();(root/'bridge/worker.py').write_text('changed')
            (root/'LOCK.json').write_text(json.dumps({'bridge_version':'0.1.0','files':{'bridge/worker.py':'a'*64}}))
            with patch('bridge.runtime.ROOT',root):
                with self.assertRaises(ValueError):verify_install()
    def test_synthetic_never_release_even_native_e5(self):
        x=fixture();p=x['forgaryon_project'];s=p['regulatory_scope']
        rules=loads((ROOT/'vendor/forgaryon/regulatory_rules.json').read_text())['rules']
        s.update(jurisdiction={'country':'MX','state':'Synthetic state','municipality':'Synthetic municipality'},
                 declared_processes_complete=True,declared_hazards_complete=True,required_material_zones=['Z1'])
        s['rule_reviews']=[{'rule_id':r['id'],'applicability':'applies','reviewer':'Synthetic test',
                            'evidence_id':'PDF1','source_checked_on':'2026-10-28'} for r in rules]
        s['checks']=[{'rule_id':r['id'],'check_id':c,'status':'met','evidence_id':'PDF1'} for r in rules for c in r['checks']]
        s['material_zones']=[{'id':'Z1','required_properties':['approved_for_use'],
            'selected_option_id':'A','technical_approval':'Synthetic only','line_ids':['H02'],
            'options':[{'id':'A','properties':{'approved_for_use':True},'evidence_id':'PDF1',
                        'quoted_price_id':'H02','installed_cost':'100','annual_maintenance':'5','service_life_years':'10'}]}]
        p['design'].update(status='confirmed',issues=[])
        p.update(estimate_stage='final_quote',budget='250000',responsible_approval=True,price_review_approved=True)
        for r in x['reviews']:r['status']='pass'
        for g in x['gates']:g['status']='pass'
        r=execute(x);self.assertEqual(r['forgaryon']['result']['state'],'E5')
        self.assertEqual(r['state'],'REVIEW');self.assertFalse(r['report_handoff']['release_eligible'])
        # Branch test only: declared records are not authenticated by the code.
        x['case_kind']='live';r=execute(x)
        self.assertEqual(r['state'],'READY_INTERNAL');self.assertFalse(r['external_action_authorized'])
        x['aethryon_job']['tasks'][0]['args']['nox']='1'
        self.assertFalse(execute(x)['report_handoff']['release_eligible'])
    def test_future_regulatory_review_rejected(self):
        x=fixture();x['forgaryon_project']['regulatory_scope']['rule_reviews']=[{'source_checked_on':'2026-11-01'}]
        with self.assertRaises(ValueError):execute(x)
    def test_cli_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            i=Path(tmp)/'in.json';o=Path(tmp)/'out.json';i.write_text(canonical(fixture()));o.write_text('preserve')
            r=subprocess.run([sys.executable,'-m','bridge',str(i),'--output',str(o)],cwd=str(ROOT),capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertEqual(o.read_text(),'preserve')

if __name__=='__main__':unittest.main()
