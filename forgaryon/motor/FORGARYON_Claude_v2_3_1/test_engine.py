import copy,json,pathlib,unittest
from decimal import Decimal as D
from engine import run,quantity,match_price,scenarios,Invalid
BASE=json.loads((pathlib.Path(__file__).parent/'examples/project.json').read_text())
class Tests(unittest.TestCase):
 def test_empty_scope(self):self.blocked(lambda p:p.update(lines=[]))
 def test_invalid_date(self):self.blocked(lambda p:p.update(date='invalid'))
 def test_reference(self):
  r=run(BASE);self.assertEqual(r['state'],'E3');self.assertEqual(r['totals']['direct'],'1740.11');self.assertEqual(r['totals']['sale_total'],'2861.27')
 def test_idempotent(self):self.assertEqual(run(BASE),run(BASE))
 def test_input_immutable(self):
  p=copy.deepcopy(BASE);run(p);self.assertEqual(p,BASE)
 def blocked(self,edit):
  p=copy.deepcopy(BASE);edit(p);r=run(p);self.assertEqual(r['state'],'BLOCKED',r);self.assertIsNone(r['totals']);self.assertTrue(r['issues'])
 def test_zero_productivity(self):self.blocked(lambda p:p['lines'][0]['resources'][2].update(output_per_period='0'))
 def test_null_quantity(self):self.blocked(lambda p:p['lines'][0]['generator'].update(value=None))
 def test_negative_quantity(self):self.blocked(lambda p:p['lines'][0]['generator'].update(value='-1'))
 def test_nan(self):self.blocked(lambda p:p['prices'][0].update(amount='NaN'))
 def test_infinite(self):self.blocked(lambda p:p['prices'][0].update(amount='Infinity'))
 def test_bool(self):self.blocked(lambda p:p['prices'][0].update(amount=True))
 def test_unit(self):self.blocked(lambda p:p['lines'][0]['resources'][0].update(unit='kg'))
 def test_generator_unit(self):self.blocked(lambda p:p['lines'][0].update(unit='m2'))
 def test_duplicates(self):self.blocked(lambda p:p['lines'].append(copy.deepcopy(p['lines'][0])))
 def test_coverage(self):self.blocked(lambda p:p['design']['required_coverage'].append('MISSING'))
 def test_duplicate_coverage(self):
  def edit(p):
   l=copy.deepcopy(p['lines'][0]);l['id']='NEW';p['lines'].append(l)
  self.blocked(edit)
 def test_unknown_price(self):self.blocked(lambda p:p['lines'][0]['resources'][0].update(price_id='NOTHERE'))
 def test_tax_unknown(self):self.blocked(lambda p:p['prices'][0].update(tax_basis='unknown'))
 def test_false_exact(self):self.blocked(lambda p:p['prices'][0].update(spec_observed='Different profile'))
 def test_equivalent_unapproved(self):self.blocked(lambda p:p['prices'][0].update(match='equivalent'))
 def test_mismatch(self):self.blocked(lambda p:p['prices'][0].update(match='not_comparable'))
 def test_markup_double(self):self.blocked(lambda p:p['lines'][0].update(cost_basis='sale'))
 def test_indirect_double(self):self.blocked(lambda p:p['commercial'].update(indirect_fixed='10'))
 def test_margin_invalid(self):self.blocked(lambda p:p['commercial'].update(profit_mode='margin',profit_rate='.9',commission_rate='.1'))
 def test_cut_A_pending(self):self.blocked(lambda p:p['lines'][0].update(cut_case='A'))
 def test_cut_B_missing(self):self.blocked(lambda p:p['lines'][0].update(cut_case='B',technical_basis='technical note'))
 def test_cut_B(self):
  p=copy.deepcopy(BASE);p['lines'][0].update(cut_case='B',technical_basis='approved drawing',reinforcement_design='drawing 01');self.assertEqual(run(p)['state'],'E3')
 def test_gross(self):
  p=copy.deepcopy(BASE['prices'][0]);p.update(amount='116',tax_basis='gross');self.assertEqual(match_price(p),D('100'))
 def test_pack(self):
  p=copy.deepcopy(BASE);r=p['lines'][0]['resources'][0];r.update(mode='pack_project',pack_size='1');o=run(p);self.assertEqual(o['state'],'E3');self.assertGreater(D(o['totals']['direct']),D(run(BASE)['totals']['direct']))
 def test_excluded(self):
  p=copy.deepcopy(BASE);p['lines'].append({'id':'EX','scope':'excluded'});self.assertEqual(run(p)['totals'],run(BASE)['totals'])
 def test_emit_gate(self):
  p=copy.deepcopy(BASE);p['design'].update(status='confirmed',issues=[]);p.update(responsible_approval=True,price_review_approved=True);self.assertEqual(run(p)['state'],'E5')
 def test_no_approval(self):
  p=copy.deepcopy(BASE);p.update(responsible_approval=True,price_review_approved=True);self.assertEqual(run(p)['state'],'E3')
 def test_monotone_price(self):
  p=copy.deepcopy(BASE);p['prices'][0]['amount']='800';self.assertGreater(D(run(p)['totals']['sale_total']),D(run(BASE)['totals']['sale_total']))
 def test_monotone_productivity(self):
  p=copy.deepcopy(BASE);p['lines'][0]['resources'][2]['output_per_period']='40';self.assertGreater(D(run(p)['totals']['sale_total']),D(run(BASE)['totals']['sale_total']))
 def test_scenarios(self):
  ss=json.loads((pathlib.Path(__file__).parent/'examples/scenarios.json').read_text());r=scenarios(BASE,ss);self.assertEqual(r['BASE'],run(BASE));self.assertEqual(len(r),3)
 def test_area(self):self.assertEqual(quantity({'kind':'area','length':'2','width':'3'}),(D(6),'m2'))
 def test_perimeter(self):self.assertEqual(quantity({'kind':'perimeter','width':'2','height':'1'}),(D(6),'m'))
 def test_three_sides(self):self.assertEqual(quantity({'kind':'three_sides','width':'2','height':'1'}),(D(4),'m'))
 def test_walls_invalid(self):
  with self.assertRaises(Invalid):quantity({'kind':'walls','length':'1','width':'1','height':'1','openings':'5'})
 def test_margin_commission(self):
  p=copy.deepcopy(BASE);p['commercial'].update(profit_mode='margin',profit_rate='.2',commission_rate='.1');r=run(p);self.assertEqual(r['totals']['sale_net'],'2610.17')
if __name__=='__main__':unittest.main()
