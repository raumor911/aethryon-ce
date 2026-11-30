"""SPEKTR 0.2.1 stage contracts — synthetic regression."""
import copy
import json
import unittest
from pathlib import Path
from spektr.agent_validation import validate_stages, StageContractError

ROOT=Path(__file__).resolve().parent.parent

def load(path):return json.loads((ROOT/path).read_text(encoding='utf8'))

def fixture(name):
    stages=[load(f'examples/{x}-{name}-stage.json') for x in ('stratos','axon','morpho')]
    return [*stages,load(f'examples/{name}_case.json'),load(f'examples/{name}_solution.json')['evidence']]

class AgentContracts(unittest.TestCase):
    def test_modular(self):
        r=validate_stages(*fixture('modular'))
        self.assertEqual(r['dimension_results']['DIM-LOC']['value'],'13.86030')
        self.assertEqual(r['dimension_results']['DIM-LOC']['status'],'estimated')
        self.assertFalse(r['forgaryon_execution_authorized'])
        self.assertFalse(r['gate_decisions_authorized'])
    def test_software(self):
        r=validate_stages(*fixture('software'))
        self.assertEqual(r['dimension_results'],{})
        self.assertEqual(r['critical_unresolved_requirement_ids'],['R1'])
    def test_model_vendor_independent(self):
        t=fixture('modular')
        for d in t[:3]:d['model_provenance']['provider']='anthropic';d['model_provenance']['model']='claude-fixture'
        self.assertEqual(validate_stages(*t)['dimension_results']['DIM-LOC']['value'],'13.86030')
    def test_mismatched_case(self):
        t=fixture('modular');t[1]['case_id']='OTHER'
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_mismatched_revision(self):
        t=fixture('modular');t[1]['revision']=2
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_unknown_need_reference(self):
        t=fixture('modular');t[1]['payload']['requirements'][0]['need_ids']=['N-NOT-THERE']
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_missing_parent(self):
        t=fixture('modular');t[1]['payload']['system_nodes'][1]['parent_id']='BAD'
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_tree_depth_mismatch(self):
        t=fixture('modular');t[1]['payload']['system_nodes'][2]['level']=1
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_float_for_dimension_rejected(self):
        t=fixture('modular');t[1]['payload']['dimension_rules'][0]['inputs']['length_m']=5.898
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_unknown_dimension_must_not_have_values(self):
        t=fixture('modular');t[1]['payload']['dimension_rules'][0]['status']='unknown'
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_mother_grade_not_for_software(self):
        t=fixture('software');t[2]['payload']['relations'][0]['grade']='A'
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_duplicate_relation_pair_rejected(self):
        t=fixture('software');r=copy.deepcopy(t[2]['payload']['relations'][0]);r['grade']='conflicts_with';t[2]['payload']['relations'].append(r)
        # Different semantics use distinct directed vs undirected keys; this should fail on contradiction.
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_false_visual_proof_rejected(self):
        t=fixture('modular');t[2]['payload']['visualization_brief']['is_engineering_proof']=True
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_critical_estimated_remains_unresolved(self):
        t=fixture('modular');r=validate_stages(*t)
        self.assertIn('R1',r['critical_unresolved_requirement_ids'])
        self.assertTrue(r['review_required'])
    def test_missing_context_medium(self):
        t=fixture('modular');t[0]['payload']['context_media'].pop()
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_known_evidence_missing(self):
        t=fixture('modular');t[0]['payload']['needs'][0]['evidence_ids']=['E-FAKE']
        with self.assertRaises(StageContractError):validate_stages(*t)
    def test_schema_validation_when_available(self):
        try:import jsonschema
        except ImportError:self.skipTest('jsonschema optional independent QA library')
        for domain in ('modular','software'):
            for agent in ('stratos','axon','morpho'):
                schema=load(f'schemas/{agent}-output.schema.json');stage=load(f'examples/{agent}-{domain}-stage.json')
                jsonschema.Draft202012Validator.check_schema(schema)
                jsonschema.validate(stage,schema)

if __name__=='__main__':unittest.main()
