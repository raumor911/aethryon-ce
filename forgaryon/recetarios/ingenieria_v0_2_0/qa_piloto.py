#!/usr/bin/env python3
"""E3 engineering-overlay QA. Only standard library. No project release capability."""
import sys, json, pathlib, hashlib, unittest
from decimal import Decimal as D, ROUND_CEILING
ROOT=pathlib.Path(__file__).resolve().parent

def payload(name): return json.loads((ROOT/name).read_text(encoding='utf-8'))
class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=payload('recetas_piloto_v0_2_0.json')
        cls.base=payload('recetario_ce_v0_1_1.json')
        cls.pilots={p['base_apu_id']:p for p in cls.r['pilot_recipes']}
        cls.recipes={a['id']:a for a in cls.base['recipes']}
    def test_v011_baseline_integrity(self):
        b=(ROOT/'recetario_ce_v0_1_1.json').read_bytes()
        self.assertEqual(hashlib.sha256(b).hexdigest(),self.r['baseline']['sha256'])
    def test_no_more_than_two_pilots(self):
        self.assertEqual(set(self.pilots),{'APU-001','APU-002'})
    def test_sources_and_math(self):
        for id,rec in self.recipes.items():
            if id not in self.pilots:continue
            sub=sum((D(r['calculated_amount']) for r in rec['resources']),D(0))
            ref=D(rec['historical_price']['direct_from_apu'])
            self.assertLess(abs(sub-ref),D('0.01'))
            self.assertTrue(all(r.get('provenance',{}).get('cell') for r in rec['resources']))
    def test_gate_not_approved(self):
        for p in self.pilots.values():
            self.assertEqual(p['release_state'],'ENGINEERING_DRAFT_E3')
            self.assertFalse(p['gates'][0]['approval_required'])
            self.assertTrue(all(g['state']=='PENDING' for g in p['gates'][1:]))
    def test_method_alternates_blocked(self):
        self.assertEqual(self.pilots['APU-001']['method_variants'][1]['resource_breakdown_available'],False)
        self.assertEqual(self.pilots['APU-002']['method_variants'][1]['resource_breakdown_available'],False)
    def test_reinforcement_bar_rounding(self):
        b=next(x for x in self.recipes['APU-002']['resources'] if x['source_resource_code']=='PTR-3X2')
        d=D(b['effective_quantity_per_concept'])*D(4)
        self.assertEqual(d,D('0.700'))
        self.assertEqual(int(d.to_integral_value(rounding=ROUND_CEILING)),1)
        self.assertEqual(d*D('6'),D('4.200'))
        self.assertEqual((D(1)-d)*D('6'),D('1.800'))
    def test_for_garyon_native_e3(self):
        for id in self.pilots:
            i=payload(f'native_inputs/{id}-4ML-SYNTHETIC.json')
            o=payload(f'native_results/{id}-4ML-SYNTHETIC.json')
            self.assertEqual(i['schema_version'],'2.3.0')
            self.assertTrue(o.get('ok'))
            self.assertTrue(o.get('provisional'))
            self.assertEqual(o['result']['state'],'E3')
            self.assertTrue(any(a['module']=='M02C' and a['status']=='REVIEW' for a in o['result']['audit']))
            expected=D('1068.06') if id=='APU-001' else D('1160.07')
            self.assertEqual(D(o['result']['totals']['direct']),expected)
    def test_no_current_prices_claimed(self):
        for rec in self.recipes.values():
            if rec['id'] in self.pilots:self.assertEqual(rec['price_status'],'HISTORICAL_NOT_CURRENT')
    def test_historical_provenance_stays_v011(self):
        self.assertEqual(self.base['revision'],'0.1.1')
        self.assertEqual(self.r['baseline']['altered'],False)
        self.assertTrue(self.r['compatibility']['production_approval'] is False)
if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(PilotTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
