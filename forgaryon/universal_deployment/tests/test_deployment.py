import copy
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from examples_factory import modular_plan,business_plan,technical_plan,construction_plan,task
from forgaryon.universal_engine import quantify
from forgaryon.deployment_engine import generate_deployment
from forgaryon.contracts import ROOT,financial_projection
from forgaryon._quantification_v1.core_engine import quantify as old_quantify,PlanError,canonical,digest
from forgaryon.deployment_profiles import ACTIONS

class DeploymentTests(unittest.TestCase):
    def blocked(self,p):
        with self.assertRaises(PlanError):quantify(p)

    def test_domain_golden_sequences_and_costs(self):
        for build,order,cost in [
            (modular_plan,['PREFAB','TRANSPORT','ASSEMBLE','COMMISSION'],'138100.00'),
            (business_plan,['VALIDATE','SETUP','BUILD','DEPLOY','VERIFY','LAUNCH','OPERATE'],'75950.00'),
            (technical_plan,['BUILD','DEPLOY','VERIFY'],'67950.00'),
            (construction_plan,['DESIGN','PROCURE','PREPARE','CONSTRUCT','INSPECT','HANDOVER'],'88100.00')]:
            with self.subTest(domain=build.__name__):
                r=quantify(build());self.assertEqual(r['deployment_execution_plan']['execution_order'],order)
                self.assertEqual(r['quantification']['scenarios']['base']['totals']['total_cost'],cost)

    def test_frozen_financial_engine_exact_equality(self):
        for build in (modular_plan,business_plan,technical_plan,construction_plan):
            p=build();self.assertEqual(quantify(p)['quantification'],old_quantify(financial_projection(p)))

    def test_derived_phase_barriers_and_relative_hours(self):
        d=quantify(modular_plan())['deployment_execution_plan']
        self.assertEqual(d['earliest_completion_hours'],'116')
        self.assertEqual(d['tasks'][1]['depends_on'],['PREFAB'])
        self.assertEqual(d['tasks'][1]['earliest_start_hour'],'80')

    def test_task_budgets_match_three_financial_totals(self):
        for make in (modular_plan,business_plan,technical_plan):
            r=quantify(make());tasks=r['deployment_execution_plan']['tasks']
            for scenario,fin in r['quantification']['scenarios'].items():
                self.assertEqual(sum(Decimal(t['financial_impact'][scenario]['total_cost']) for t in tasks),Decimal(fin['totals']['total_cost']))

    def test_polymorphic_axes_are_closed(self):
        p=technical_plan();p['resources'][0]['modality']='physical';self.blocked(p)
        p=modular_plan();p['resources'][0]['subtype']='tokens';self.blocked(p)

    def test_resource_descriptor_classes(self):
        a=quantify(modular_plan());b=quantify(technical_plan())
        self.assertEqual({x['model_class'] for x in a['resource_catalog']},{'PhysicalResource','HumanTimeResource'})
        self.assertEqual({x['model_class'] for x in b['resource_catalog']},{'DigitalResource','HumanTimeResource'})

    def test_engineering_discipline_matches_domain(self):
        p=construction_plan();p['deployment_plan']['tasks'][0]['action']['parameters']['discipline']='modular';self.blocked(p)

    def test_physical_modular_action_rejects_digital_module(self):
        p=modular_plan();p['resources'][0].update(modality='digital',subtype='infrastructure')
        self.blocked(p)

    def test_action_quantity_units(self):
        p=modular_plan();p['deployment_plan']['tasks'][0]['action']['parameters']['quantity_variable_id']='ASSEMBLY-H';self.blocked(p)

    def test_phase_role_domain_mismatch(self):
        p=technical_plan();p['deployment_plan']['domain']='modular';self.blocked(p)
        p=technical_plan();p['deployment_plan']['tasks'][0]['phase_id']='deploy';self.blocked(p)

    def test_action_parameters_unknown_or_wrong_type(self):
        p=technical_plan();p['deployment_plan']['tasks'][1]['action']['parameters']['shell']='rm -rf';self.blocked(p)
        p=technical_plan();p['deployment_plan']['tasks'][1]['action']['parameters']['environment']='unknown';self.blocked(p)

    def test_unknown_action_and_missing_parameter(self):
        p=technical_plan();p['deployment_plan']['tasks'][0]['action']['kind']='arbitrary.execute';self.blocked(p)
        p=technical_plan();del p['deployment_plan']['tasks'][1]['action']['parameters']['provider'];self.blocked(p)

    def test_missing_domain_phase(self):
        p=technical_plan();p['deployment_plan']['phases']=p['deployment_plan']['phases'][:2];self.blocked(p)

    def test_unknown_phase_and_empty_phase(self):
        p=technical_plan();p['deployment_plan']['tasks'][0]['phase_id']='UNKNOWN';self.blocked(p)
        p=modular_plan();p['deployment_plan']['phases'].append({'id':'design','role':'design','depends_on':[]});self.blocked(p)

    def test_task_cycle_and_phase_cycle(self):
        p=technical_plan();p['deployment_plan']['tasks'][0]['depends_on']=['VERIFY'];self.blocked(p)
        p=technical_plan();p['deployment_plan']['phases'][0]['depends_on']=['verify'];self.blocked(p)

    def test_unresolved_dependency(self):
        p=technical_plan();p['deployment_plan']['tasks'][0]['depends_on']=['NO-TASK'];self.blocked(p)

    def test_budget_leaf_double_assignment(self):
        p=technical_plan();t=p['deployment_plan']['tasks'][2];t['quantified_node_ids']=['BUILD-UX'];t['cost_treatment']='quantified';self.blocked(p)

    def test_unowned_leaf_and_assembly_assignment(self):
        p=technical_plan();p['deployment_plan']['tasks'][0]['quantified_node_ids']=['BUILD-BE'];self.blocked(p)
        p=technical_plan();p['deployment_plan']['tasks'][0]['quantified_node_ids']=['MODULE'];self.blocked(p)

    def test_no_implicit_zero_cost_for_task(self):
        p=technical_plan();p['deployment_plan']['tasks'][2]['cost_treatment']='quantified';self.blocked(p)
        p=technical_plan();p['deployment_plan']['tasks'][2]['cost_rationale']='';self.blocked(p)

    def test_durations_strict_no_floats(self):
        for value in (1.5,'-1',None):
            p=technical_plan();p['deployment_plan']['tasks'][0]['duration_hours']=value;self.blocked(p)
        p=technical_plan();p['deployment_plan']['tasks'][0]['duration_hours']='0';self.blocked(p)

    def test_recurring_operation_is_activation_marker(self):
        r=quantify(business_plan());last=r['deployment_execution_plan']['tasks'][-1]
        self.assertEqual(last['execution_kind'],'recurring_operation');self.assertEqual(last['duration_hours'],'0')
        self.assertEqual(last['financial_impact']['base']['opex']['total_cost'],'17350.00')

    def test_artifact_type_mismatch(self):
        p=technical_plan();p['deployment_plan']['external_artifacts'][0]['kind']='design';self.blocked(p)

    def test_missing_artifact_duplicate_output(self):
        p=technical_plan();p['deployment_plan']['tasks'][0]['action']['parameters']['input_artifact_id']='MISSING';self.blocked(p)
        p=technical_plan();p['deployment_plan']['tasks'][1]['action']['parameters']['output_artifact_id']='RELEASE';self.blocked(p)

    def test_artifact_producer_requires_dependency(self):
        p=business_plan();verify=next(t for t in p['deployment_plan']['tasks'] if t['id']=='VERIFY');verify['depends_on']=[]
        self.blocked(p)

    def test_artifact_external_evidence(self):
        p=technical_plan();p['deployment_plan']['external_artifacts'][0]['evidence_ids']=['MISSING'];self.blocked(p)

    def test_no_external_actions_or_authorization(self):
        p=technical_plan();r=quantify(p);d=r['deployment_execution_plan']
        self.assertFalse(r['actions_executed']);self.assertFalse(r['external_action_authorized'])
        self.assertFalse(d['actions_executed'])
        for t in d['tasks']:self.assertEqual(t['execution_status'],'NOT_EXECUTED')
        p['deployment_plan']['external_actions_enabled']=True;self.blocked(p)

    def test_financial_hash_and_input_mismatch(self):
        p=technical_plan();r=old_quantify(financial_projection(p));r['project_id']='OTHER'
        with self.assertRaises(PlanError):generate_deployment(p,r)
        r=old_quantify(financial_projection(p));p['variables'][0]['values']['base']='999'
        with self.assertRaises(PlanError):generate_deployment(p,r)

    def test_input_unchanged_and_parallel_same(self):
        p=technical_plan();old=copy.deepcopy(p);a=quantify(p)
        self.assertEqual(canonical(a),canonical(quantify(p,parallel=False)));self.assertEqual(p,old)

    def test_stable_topology_under_task_and_phase_permutations(self):
        p=business_plan();a=quantify(p)['deployment_execution_plan'];p['deployment_plan']['tasks'].reverse();p['deployment_plan']['phases'].reverse()
        b=quantify(p)['deployment_execution_plan']
        self.assertEqual(a['tasks'],b['tasks']);self.assertEqual(a['execution_order'],b['execution_order'])

    def test_unknown_fields_and_duplicate_phase_ids(self):
        p=technical_plan();p['deployment_plan']['tasks'][0]['unsafe']=True;self.blocked(p)
        p=technical_plan();p['deployment_plan']['phases'].append(copy.deepcopy(p['deployment_plan']['phases'][0]));self.blocked(p)

    def test_fractional_duration_is_exact(self):
        p=technical_plan()
        for t in p['deployment_plan']['tasks']:t['duration_hours']='0.1'
        self.assertEqual(quantify(p)['deployment_execution_plan']['earliest_completion_hours'],'0.3')

    def test_schema_registry_action_parity(self):
        schema=json.loads((ROOT/'execution-plan.schema.json').read_text())
        kinds={a['properties']['kind']['const'] for a in schema['$defs']['deployment_action']['oneOf']}
        self.assertEqual(kinds,set(ACTIONS))

    def test_all_registered_actions_have_positive_cross_domain_fixture(self):
        seen=set()
        for make in (modular_plan,business_plan,technical_plan,construction_plan):
            p=make();quantify(p)
            seen.update(t['action']['kind'] for t in p['deployment_plan']['tasks'])
        self.assertEqual(seen,set(ACTIONS))

    def test_deep_operational_dag_without_recursive_scheduler(self):
        p=technical_plan();previous='VERIFY'
        for i in range(1200):
            identifier='V'+str(i).zfill(4)
            p['deployment_plan']['tasks'].append(task(identifier,'verify','digital.verify','PREVIEW','REPORT'+str(i),
                {'checks':['smoke'],'acceptance_criteria_ref':'fixture://acceptance'},duration='0',kind='milestone',deps=[previous]))
            previous=identifier
        r=quantify(p)['deployment_execution_plan']
        self.assertEqual(len(r['tasks']),1203);self.assertEqual(r['earliest_completion_hours'],'83')

    def test_implementation_manifest_and_envelope_hash(self):
        r=quantify(modular_plan());sha=r.pop('result_sha256');self.assertEqual(sha,digest(r))
        self.assertIn('forgaryon/deployment_engine.py',r['implementation_files'])

    def test_independent_process_reproducibility(self):
        cmd='from examples_factory import technical_plan;from forgaryon.universal_engine import quantify,canonical;print(canonical(quantify(technical_plan())))'
        outputs=[subprocess.check_output([sys.executable,'-c',cmd],cwd=ROOT,text=True,
            env={**os.environ,'PYTHONHASHSEED':seed}) for seed in ('1','21')]
        self.assertEqual(outputs[0],outputs[1])

    def test_cli_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'result.json';out.write_text('keep')
            r=subprocess.run([sys.executable,str(ROOT/'core_engine.py'),str(ROOT/'deployment_example.json'),'--output',str(out)],capture_output=True)
            self.assertEqual(r.returncode,2);self.assertEqual(out.read_text(),'keep')

if __name__=='__main__':unittest.main()
