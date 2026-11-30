import unittest,json,copy,pathlib
from decimal import Decimal as D
from engine import run
ROOT=pathlib.Path(__file__).parent/'calibration'
H=json.loads((ROOT/'historical_project.json').read_text());C=json.loads((ROOT/'company40_project.json').read_text())
class Tests(unittest.TestCase):
 def test_reproduction(self):self.assertEqual(run(H)['totals']['sale_total'],'162710.49')
 def test_historic_commission(self):self.assertEqual(run(H)['totals']['commission'],'548.40')
 def test_40cost(self):
  t=run(C)['totals'];self.assertEqual(t['production_cost'],'126557.58');self.assertEqual(t['sale_net'],'177180.61');self.assertEqual(t['sale_total'],'205529.51')
 def test_margin_not_40(self):self.assertAlmostEqual(float(run(C)['totals']['margin_on_sale_net']),2/7,places=7)
 def test_40_enforced(self):
  p=copy.deepcopy(C);p['commercial']['profit_rate']='.35';self.assertEqual(run(p)['state'],'BLOCKED')
 def test_historical_not_emit(self):
  p=copy.deepcopy(H);p['design'].update(status='confirmed',issues=[]);p.update(responsible_approval=True,price_review_approved=True);self.assertEqual(run(p)['state'],'E3')
 def test_historical_guard(self):
  p=copy.deepcopy(H);p['purpose']='new_quote';self.assertEqual(run(p)['state'],'BLOCKED')
 def test_quantity_parametric(self):
  p=copy.deepcopy(H);p['lines'][4]['generator']['value']='2';a=run(H)['totals'];b=run(p)['totals'];self.assertEqual(D(b['direct'])-D(a['direct']),D('12209.28'));self.assertGreater(D(b['sale_total']),D(a['sale_total']))
 def test_internal_commission_not_added(self):
  p=copy.deepcopy(H);p['commercial']['commission_rate']='0';self.assertEqual(run(p)['totals']['sale_net'],run(H)['totals']['sale_net'])
 def test_company_commission(self):
  p=copy.deepcopy(C);p['commercial']['commission_rate']='.04';t=run(p)['totals'];self.assertEqual(t['sale_net'],'177180.61');self.assertLess(float(t['retained_markup_on_cost']),.4)
 def test_company_commission_protected(self):
  p=copy.deepcopy(C);p['commercial'].update(commission_rate='.04',protect_company_markup_after_commission=True);t=run(p)['totals'];self.assertAlmostEqual(float(t['retained_markup_on_cost']),.4,places=7)
 def test_line_tolerance(self):
  r=json.loads((ROOT/'calibration_report.json').read_text());self.assertLess(D(r['max_line_error_pct']),D('5'))
if __name__=='__main__':unittest.main()
