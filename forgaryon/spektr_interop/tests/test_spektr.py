import copy
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from spektr.core import ContractError, d, read_json, sha256, validate_solution
from spektr.model_adapter import normalize_model_response
from spektr.forgaryon_bridge import make_handoff, execute_with_existing_forgaryon
P=read_json(ROOT/'policies/policy.json')
F=read_json(ROOT/'examples/modular_solution.json')

class SpektrContracts(unittest.TestCase):
    def test_modular_unknown_block(self):
        r=validate_solution(F,P)
        self.assertFalse(r['handoff_eligible'])
        self.assertIn('critical_requirements_unresolved',r['blockers'])
        self.assertEqual(r['component_areas_m2']['CMP1'],'13.86030')
        self.assertTrue(r['human_approval_required'])
    def test_software_domain(self):
        r=validate_solution(read_json(ROOT/'examples/software_solution.json'),P)
        self.assertEqual(r['component_areas_m2'],{})
        self.assertFalse(r['handoff_eligible'])
    def test_unknown_data_not_zero(self):
        x=copy.deepcopy(F); x['components'][0]['status']='unknown'
        with self.assertRaises(ContractError):validate_solution(x,P)
    def test_not_float(self):
        with self.assertRaises(ContractError):d(2.35,'test')
    def test_not_negative(self):
        with self.assertRaises(ContractError):d('-1','test')
    def test_no_unknown_fields(self):
        x=copy.deepcopy(F);x['llm_price_guess']=100
        with self.assertRaises(ContractError):validate_solution(x,P)
    def test_need_and_component_trace(self):
        x=copy.deepcopy(F);x['requirements'][0]['need_ids']=['N-DOES-NOT-EXIST']
        with self.assertRaises(ContractError):validate_solution(x,P)
        y=copy.deepcopy(F);y['components'][0]['requirement_ids']=['R-MISSING']
        with self.assertRaises(ContractError):validate_solution(y,P)
    def test_parent_cycle(self):
        x=copy.deepcopy(F);x['components'].append(copy.deepcopy(x['components'][0]));x['components'][1]['id']='CMP2'
        x['components'][0]['parent_id']='CMP2';x['components'][1]['parent_id']='CMP1'
        with self.assertRaises(ContractError):validate_solution(x,P)
    def test_no_zero_price_default(self):
        r=make_handoff(F,P,mapping=[{'spektr_component_id':'CMP1','forgaryon_node_id':'FACTORY-COST'}])
        self.assertEqual(r['status'],'BLOCKED')
        self.assertIn('forgaryon_plan_missing',r['blockers'])
    def test_model_provider(self):
        x=copy.deepcopy(F);x['model_provenance']['provider']='openai'
        y=normalize_model_response(json.dumps(x),provider='openai')
        self.assertEqual(y,x)
        with self.assertRaises(ContractError):normalize_model_response(json.dumps(x),provider='anthropic')
        with self.assertRaises(ContractError):normalize_model_response('```json\n{}\n```',provider='openai')
    def test_stable_hash(self):
        a={'a':'1','b':2};b={'b':2,'a':'1'}
        self.assertEqual(sha256(a),sha256(b))
    def test_real_forgaryon_engine(self):
        base=ROOT.parent/'universal_deployment'
        if not (base/'forgaryon/universal_engine.py').exists(): self.skipTest('External FORGARYON Universal 0.2 not installed')
        sys.path.insert(0,str(base))
        plan=read_json(base/'examples/modular_project.json')
        clean=copy.deepcopy(F)
        clean['requirements'][0]['status']='known'
        clean['components'][0]['quantity']='2'
        clean['components'][0]['status']='known'
        clean['alternatives'][0]['status']='known'
        for g in clean['gates']:g['status']='pass';g['reason']='Synthetic controlled fixture only (not real-world approval)'
        mapping=[{'spektr_component_id':'CMP1','forgaryon_node_id':'FACTORY-COST'}]
        result=execute_with_existing_forgaryon(clean,P,plan,mapping,review_verified=True)
        self.assertEqual(result['handoff']['status'],'READY_FOR_ENGINE')
        self.assertTrue(result['handoff']['aethryon_review_verified'])
        self.assertFalse(result['handoff']['external_action_authorized'])
        self.assertTrue(result['handoff']['human_approval_required'])
        self.assertIn('quantification',result['forgaryon_result'])
        self.assertIn('deployment_execution_plan',result['forgaryon_result'])
    def test_host_review_is_required(self):
        x=copy.deepcopy(F)
        x['requirements'][0]['status']='known'
        x['components'][0]['status']='known'
        x['alternatives'][0]['status']='known'
        for gate in x['gates']:gate['status']='pass'
        h=make_handoff(x,P,mapping=[{'spektr_component_id':'CMP1','forgaryon_node_id':'FACTORY-COST'}])
        self.assertIn('aethryon_review_not_verified',h['blockers'])
    def test_forgaryon_hash_and_mapping(self):
        base=ROOT.parent/'universal_deployment'
        plan=read_json(base/'examples/modular_project.json')
        bad=[{'spektr_component_id':'CMP1','forgaryon_node_id':'MISSING'}]
        with self.assertRaises(ContractError):make_handoff(F,P,mapping=bad,forgaryon_plan=plan)

if __name__=='__main__':unittest.main()
