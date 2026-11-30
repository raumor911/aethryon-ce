import unittest,copy,json,pathlib
from decimal import Decimal as D
from engine import run,number,money,Invalid
from budget import assess,compare_alternative
ROOT=pathlib.Path(__file__).parent/'budget_examples'
P=json.loads((ROOT/'base_project.json').read_text());A=json.loads((ROOT/'alternative_project.json').read_text())
class Tests(unittest.TestCase):
 def check(self,price,stage):return assess({'budget':'100','estimate_stage':stage,'budget_basis':'gross'},{'sale_total':price},number,money,Invalid)
 def test_prelim_upper(self):self.assertEqual(self.check('115','preliminary')['status'],'WITHIN_BAND')
 def test_prelim_above(self):self.assertEqual(self.check('115.01','preliminary')['status'],'ABOVE_BAND')
 def test_prelim_lower(self):self.assertEqual(self.check('85','preliminary')['status'],'WITHIN_BAND')
 def test_prelim_below(self):self.assertEqual(self.check('84.99','preliminary')['status'],'BELOW_BAND')
 def test_final_upper(self):self.assertEqual(self.check('105','final_quote')['status'],'WITHIN_BAND')
 def test_final_above(self):self.assertFalse(self.check('105.01','final_quote')['final_fit'])
 def test_underbudget_no_padding(self):self.assertTrue(self.check('70','final_quote')['final_fit']);self.assertEqual(self.check('70','final_quote')['calculated_price'],'70.00')
 def test_zero_budget(self):
  with self.assertRaises(Invalid):assess({'budget':'0'},{'sale_total':'100'},number,money,Invalid)
 def test_net_basis(self):self.assertEqual(assess({'budget':'100','budget_basis':'net'},{'sale_total':'116','sale_net':'100'},number,money,Invalid)['deviation'],'0')
 def test_unchanged_price(self):
  p=copy.deepcopy(P);p['estimate_stage']='final_quote';self.assertEqual(run(P)['totals']['sale_total'],run(p)['totals']['sale_total'])
 def test_optional_saving(self):self.assertGreater(D(compare_alternative(P,A,run)['saving_total_mxn']),0)
 def test_essential_protected(self):
  p=copy.deepcopy(P);p['essential_coverage'].append('H08')
  with self.assertRaises(ValueError):compare_alternative(p,A,run)
 def test_policy_unchanged(self):
  a=copy.deepcopy(A);a['commercial']['profit_rate']='.30'
  with self.assertRaises(ValueError):compare_alternative(P,a,run)
 def test_final_not_emit_above5(self):
  p=copy.deepcopy(P);p.update(estimate_stage='final_quote',responsible_approval=True,price_review_approved=True,budget_overrun_approval=True);p['design'].update(status='confirmed',issues=[]);self.assertEqual(run(p)['state'],'E3')
 def test_final_emit_no_overrun(self):
  p=copy.deepcopy(A);p.update(estimate_stage='final_quote',responsible_approval=True,price_review_approved=True);p['design'].update(status='confirmed',issues=[]);self.assertEqual(run(p)['state'],'E5')
 def test_final_overrun_needs_acceptance(self):
  p=copy.deepcopy(A);p.update(estimate_stage='final_quote',responsible_approval=True,price_review_approved=True,budget='175000');p['design'].update(status='confirmed',issues=[]);self.assertEqual(run(p)['state'],'E3');p['budget_overrun_approval']=True;self.assertEqual(run(p)['state'],'E5')
if __name__=='__main__':unittest.main()
