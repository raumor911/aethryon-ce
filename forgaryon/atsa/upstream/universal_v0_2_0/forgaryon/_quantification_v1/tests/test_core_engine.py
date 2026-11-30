import copy
from decimal import Decimal, getcontext
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from core_engine import (quantify, UniversalEngine, PlanError, canonical, load_json,
                         digest, minor_units, ContractValidator, ROOT)
from examples_factory import software_plan, minimal_plan, all_examples, assembly, variable, use


class UniversalTests(unittest.TestCase):
    def assert_blocked(self, p):
        with self.assertRaises(PlanError): quantify(p)

    def test_three_scenarios_independent_golden_values(self):
        r=quantify(software_plan())
        self.assertEqual({s:o['totals']['total_cost'] for s,o in r['scenarios'].items()},
                         {'optimistic':'51900.00','base':'67950.00','stress':'91250.00'})
        self.assertEqual(r['scenarios']['base']['totals']['capex']['total_cost'],'50600.00')
        self.assertEqual(r['scenarios']['base']['totals']['opex']['total_cost'],'17350.00')

    def test_all_resource_ontologies_and_four_domains(self):
        self.assertEqual({r['kind'] for r in software_plan()['resources']}, {'consumable','human_time','fixed_asset'})
        for name,p in all_examples().items():
            with self.subTest(domain=name):
                out=quantify(p)
                totals=[Decimal(out['scenarios'][s]['totals']['total_cost']) for s in ('optimistic','base','stress')]
                self.assertLessEqual(totals[0],totals[1]);self.assertLessEqual(totals[1],totals[2])

    def test_no_domain_logic_in_names(self):
        p=minimal_plan();a=quantify(p)
        p['resources'][0]['name']='A completely different product'
        self.assertEqual(a['scenarios']['base']['totals'],quantify(p)['scenarios']['base']['totals'])

    def test_capex_opex_orthogonal_to_resource_type(self):
        p=minimal_plan();p['resources'][0]['kind']='fixed_asset';p['nodes'][0]['cost_class']='opex'
        r=quantify(p)['scenarios']['base']['totals']
        self.assertEqual(r['capex']['total_cost'],'0.00');self.assertEqual(r['opex']['total_cost'],'10.00')

    def test_monthly_explicit_window(self):
        p=minimal_plan();p['horizon']['months']=6
        p['nodes'][0]['schedule']={'kind':'recurring','start_month':2,'end_month_exclusive':5,'interval_months':1}
        r=quantify(p)['scenarios']['base'];self.assertEqual([e['month'] for e in r['ledger']],[2,3,4])
        self.assertEqual(r['totals']['total_cost'],'30.00')

    def test_annual_boundary_12_and_13_months(self):
        for months,expected in [(12,'10.00'),(13,'20.00')]:
            p=minimal_plan();p['horizon']['months']=months
            p['nodes'][0]['schedule']={'kind':'recurring','start_month':0,'end_month_exclusive':months,'interval_months':12}
            self.assertEqual(quantify(p)['scenarios']['base']['totals']['total_cost'],expected)

    def test_calendar_months_ignore_day_length(self):
        p=minimal_plan();p['horizon']={'start_date':'2024-02-01','months':13}
        self.assertEqual(quantify(p)['scenarios']['base']['monthly_cashflow'][-1]['period'],'2025-02')

    def test_outside_horizon_and_invalid_schedule(self):
        p=minimal_plan();p['nodes'][0]['schedule']['month']=1;self.assert_blocked(p)
        p=minimal_plan();p['nodes'][0]['schedule']={'kind':'recurring','start_month':0,'end_month_exclusive':2,'interval_months':1}
        self.assert_blocked(p)
        p['nodes'][0]['schedule']['end_month_exclusive']=0;self.assert_blocked(p)

    def test_empty_or_non_month_aligned_calendar(self):
        p=minimal_plan();p['horizon']['start_date']='2026-11-15';self.assert_blocked(p)
        p['horizon']['start_date']='2026-13-01';self.assert_blocked(p)
        p['horizon']={'start_date':'9999-12-01','months':2};self.assert_blocked(p)

    def test_arbitrary_finite_depth_without_recursion_limit(self):
        p=minimal_plan();p['variables'].append(variable('ONE','1',1))
        child='LEAF'
        for i in range(1500):
            nid='A'+str(i);p['nodes'].append(assembly(nid,[(child,'ONE')]));child=nid
        p['root_node_id']=child
        self.assertEqual(quantify(p)['scenarios']['base']['totals']['total_cost'],'10.00')

    def test_cycle_and_dangling_reference(self):
        p=minimal_plan();p['variables'].append(variable('ONE','1',1));p['nodes'].append(assembly('A',[('A','ONE')]))
        p['root_node_id']='A';self.assert_blocked(p)
        p['nodes'][-1]['children'][0]['node_id']='NO-SUCH';self.assert_blocked(p)

    def test_orphan_nodes_and_catalogs(self):
        p=minimal_plan();p['nodes'].append({**p['nodes'][0],'id':'ORPHAN'});self.assert_blocked(p)
        p=minimal_plan();p['variables'].append(variable('UNUSED','unit',1));self.assert_blocked(p)
        p=minimal_plan();p['resources'].append({**p['resources'][0],'id':'UNUSED'});self.assert_blocked(p)

    def test_duplicate_child_rejected(self):
        p=minimal_plan();p['variables'].append(variable('ONE','1',1))
        p['nodes'].append(assembly('A',[('LEAF','ONE'),('LEAF','ONE')]));p['root_node_id']='A';self.assert_blocked(p)

    def test_shared_dag_definition_charged_per_occurrence(self):
        p=minimal_plan(price='0.005');p['variables'] += [variable('ONE','1',1),variable('TWO','1',2)]
        p['nodes'] += [assembly('A',[('LEAF','TWO')]),assembly('B',[('LEAF','TWO')]),assembly('PROJECT',[('A','ONE'),('B','ONE')])]
        p['root_node_id']='PROJECT'
        r=quantify(p)['scenarios']['base'];self.assertEqual(r['totals']['total_cost'],'0.02')
        self.assertEqual(r['ledger'][0]['assembly_multiplicity'],{'numerator':'4','denominator':'1'})
        self.assertEqual(len(r['ledger']),1)

    def test_price_per_million_tokens(self):
        p=minimal_plan(price='50',quantity='2500000');p['resources'][0]['price_basis_quantity']='1000000'
        self.assertEqual(quantify(p)['scenarios']['base']['totals']['total_cost'],'125.00')

    def test_fractional_price_basis_exact(self):
        p=minimal_plan(price='1',quantity='1');p['resources'][0]['price_basis_quantity']='3'
        r=quantify(p)['scenarios']['base'];self.assertEqual(r['totals']['total_cost'],'0.33')
        self.assertEqual(r['ledger'][0]['unrounded_base'],{'numerator':'1','denominator':'3'})

    def test_round_half_even_without_binary_float(self):
        for value,expected in [('0.005',0),('0.015',2),('0.025',2),('0.035',4)]:
            self.assertEqual(minor_units(Fraction(value),2),expected)

    def test_minor_currency_precision_zero_and_three(self):
        self.assertEqual(quantify(minimal_plan('1.5',digits=0))['scenarios']['base']['totals']['total_cost'],'2')
        self.assertEqual(quantify(minimal_plan('1.2345',digits=3))['scenarios']['base']['totals']['total_cost'],'1.234')

    def test_qualitative_risk_applied_as_contingency_once(self):
        r=quantify(software_plan())['scenarios']['base']
        self.assertEqual(r['totals']['capex']['contingency'],'4600.00')
        self.assertEqual(r['totals']['opex']['contingency'],'650.00')

    def test_risk_combination_cap_and_audit(self):
        p=software_plan();leaf=next(n for n in p['nodes'] if n['id']=='RUN-SERVER');leaf['risk_ids']=['R-TECH','R-OPS']
        p['risk_policy']['cap_rate']='0.12'
        r=quantify(p)['scenarios']['base'];server=next(e for e in r['ledger'] if e['node_id']=='RUN-SERVER')
        self.assertEqual(server['contingency'],'120.00');self.assertTrue(server['risk_translation']['cap_applied'])
        self.assertEqual(server['risk_translation']['effective_rate'],{'numerator':'3','denominator':'25'})

    def test_unknown_unmapped_duplicate_risks(self):
        p=software_plan();p['risk_variables'][0]['level']='DESCONOCIDO';self.assert_blocked(p)
        p=software_plan();p['risk_variables'][0]['dimension_id']='NO-MAP';self.assert_blocked(p)
        p=software_plan();new={**p['risk_variables'][0],'id':'R-TECH-2'};p['risk_variables'].append(new)
        next(n for n in p['nodes'] if n['id']=='BUILD-UX')['risk_ids'].append('R-TECH-2');self.assert_blocked(p)

    def test_unused_risk_and_unordered_policy(self):
        p=software_plan()
        for n in p['nodes']:
            if 'risk_ids' in n:n['risk_ids']=[]
        self.assert_blocked(p)
        p=software_plan();p['risk_policy']['dimensions'][0]['rates']['BAJO']='0.9';self.assert_blocked(p)

    def test_missing_risk_mapping_not_defaulted(self):
        p=software_plan();del p['risk_policy']['dimensions'][0]['rates']['ALTO'];self.assert_blocked(p)

    def test_future_and_invalid_evidence_dates(self):
        p=minimal_plan();p['evidence'][0]['available_at']='2026-11-01T00:00:00Z';self.assert_blocked(p)
        p=minimal_plan();p['evidence'][0]['fact_date']='2026-99-99T00:00:00Z';self.assert_blocked(p)

    def test_timezone_offsets_compare_as_instants(self):
        p=minimal_plan();p['evidence'][0]['available_at']='2026-10-28T23:00:00-01:00'
        self.assertEqual(quantify(p)['scenarios']['base']['totals']['total_cost'],'10.00')

    def test_unknown_disputed_and_unsupported_evidence(self):
        for status in ('unknown','disputed'):
            p=minimal_plan();p['evidence'][0]['status']=status;self.assert_blocked(p)
        p=minimal_plan();p['evidence'][0]['method']=None;self.assert_blocked(p)
        p=minimal_plan();p['variables'][0]['evidence_ids']=['NOT-THERE'];self.assert_blocked(p)

    def test_units_and_price_currency(self):
        p=minimal_plan();p['variables'][0]['unit']='USD';self.assert_blocked(p)
        p=minimal_plan();p['variables'][1]['unit']='kg';self.assert_blocked(p)
        p=minimal_plan();p['variables'].append(variable('ONE','kg',1));p['nodes'].append(assembly('A',[('LEAF','ONE')]))
        p['root_node_id']='A';self.assert_blocked(p)

    def test_zero_price_allowed_but_zero_price_basis_not(self):
        self.assertEqual(quantify(minimal_plan('0'))['scenarios']['base']['totals']['total_cost'],'0.00')
        p=minimal_plan();p['resources'][0]['price_basis_quantity']='0';self.assert_blocked(p)

    def test_bad_decimal_and_unknown_are_never_zero(self):
        for bad in (None,0.1,True,'NaN','Infinity','1e2','-1'):
            p=minimal_plan();p['variables'][0]['values']['base']=bad;self.assert_blocked(p)

    def test_range_order_and_duplicate_ids(self):
        p=minimal_plan();p['variables'][0]['values']['optimistic']='20';self.assert_blocked(p)
        p=minimal_plan();p['nodes'].append(copy.deepcopy(p['nodes'][0]));self.assert_blocked(p)

    def test_unknown_fields_and_old_contract_rejected(self):
        p=minimal_plan();p['send_quote']=True;self.assert_blocked(p)
        p=minimal_plan();p['schema_version']='1.0.0';self.assert_blocked(p)
        p=minimal_plan();p['revision']=True;self.assert_blocked(p)

    def test_json_parser_rejects_duplicates_and_nonintegers(self):
        for raw in ('{"x":1,"x":2}','{"x":0.1}','{"x":NaN}','{"x":Infinity}'):
            with self.assertRaises(PlanError):load_json(raw)

    def test_parallel_and_sequential_identical(self):
        p=software_plan();self.assertEqual(canonical(quantify(p)),canonical(quantify(p,parallel=False)))

    def test_decimal_context_and_input_immutability(self):
        p=software_plan();old=copy.deepcopy(p);reference=quantify(p);precision=getcontext().prec
        try:
            getcontext().prec=3;self.assertEqual(reference,quantify(p))
        finally:getcontext().prec=precision
        self.assertEqual(p,old)

    def test_ledger_cashflow_and_total_reconcile(self):
        for out in quantify(software_plan())['scenarios'].values():
            self.assertEqual(sum(Decimal(e['total_cost']) for e in out['ledger']),Decimal(out['totals']['total_cost']))
            self.assertEqual(sum(Decimal(m['total_cost']) for m in out['monthly_cashflow']),Decimal(out['totals']['total_cost']))
            for cls in ('capex','opex'):
                self.assertEqual(sum(Decimal(e['total_cost']) for e in out['ledger'] if e['cost_class']==cls),Decimal(out['totals'][cls]['total_cost']))

    def test_cross_process_repeat_and_hash_seed(self):
        code='from core_engine import *;from examples_factory import software_plan;print(canonical(quantify(software_plan())))'
        outputs=[subprocess.check_output([sys.executable,'-c',code],cwd=str(ROOT),text=True,
                env={**os.environ,'PYTHONHASHSEED':seed}) for seed in ('1','71')]
        self.assertEqual(outputs[0],outputs[1])

    def test_hash_envelope_and_no_authorization(self):
        r=quantify(software_plan());expected=r.pop('result_sha256');self.assertEqual(expected,digest(r))
        self.assertFalse(r['external_action_authorized']);self.assertFalse(r['pricing_applied']);self.assertFalse(r['tax_applied'])
        self.assertEqual(r['status'],'EXPERIMENTAL')

    def test_numeric_bit_limit_is_explicit(self):
        p=minimal_plan();p['variables'].append(variable('BIG','1','100000000000000000'))
        child='LEAF'
        for i in range(100):
            nid='A'+str(i);p['nodes'].append(assembly(nid,[(child,'BIG')]));child=nid
        p['root_node_id']=child;self.assert_blocked(p)

    def test_event_limit_before_execution(self):
        p=minimal_plan();p['horizon']['months']=1000;p['variables'].append(variable('ONE','1',1))
        schedule={'kind':'recurring','start_month':0,'end_month_exclusive':1000,'interval_months':1}
        p['nodes']=[use('L'+str(i),'R','Q',schedule=schedule) for i in range(201)]
        p['nodes'].append(assembly('PROJECT',[(n['id'],'ONE') for n in p['nodes']]))
        p['root_node_id']='PROJECT';self.assert_blocked(p)

    def test_cli_preserves_previous_output(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'input.json';out=Path(temp)/'out.json';p.write_text(canonical(minimal_plan()));out.write_text('keep')
            r=subprocess.run([sys.executable,str(ROOT/'core_engine.py'),str(p),'--output',str(out)],text=True,capture_output=True)
            self.assertEqual(r.returncode,2);self.assertEqual(out.read_text(),'keep')

    def test_validator_rejects_unimplemented_schema_keyword(self):
        with self.assertRaises(PlanError):ContractValidator({'type':'string','format':'email'})


if __name__=='__main__':unittest.main()
