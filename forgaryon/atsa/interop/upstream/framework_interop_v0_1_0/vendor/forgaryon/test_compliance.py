import copy, json, pathlib, unittest
from compliance import assess
from engine import run

ROOT=pathlib.Path(__file__).parent
RULES=json.loads((ROOT/'regulatory_rules.json').read_text())['rules']
BASE=json.loads((ROOT/'compliance_examples/cafe_project.json').read_text())

def scope():
    s=copy.deepcopy(BASE['regulatory_scope'])
    s.update(jurisdiction={'country':'MX','state':'Estado ejemplo','municipality':'Municipio ejemplo'},
             declared_processes_complete=True,declared_hazards_complete=True,required_material_zones=['Z1'])
    s['rule_reviews']=[{'rule_id':r['id'],'applicability':'applies','reviewer':'Test reviewer',
                        'evidence_id':'TEST','source_checked_on':'2026-10-28'} for r in RULES]
    s['checks']=[{'rule_id':r['id'],'check_id':c,'status':'met','evidence_id':'TEST'} for r in RULES for c in r['checks']]
    s['material_zones']=[{'id':'Z1','required_properties':['approved_for_use'],
                          'selected_option_id':'A','technical_approval':'Test only', 'line_ids':['H02'],
                          'options':[{'id':'A','properties':{'approved_for_use':True},'evidence_id':'TEST',
                                      'quoted_price_id':'H02','installed_cost':'100','annual_maintenance':'5',
                                      'service_life_years':'10'},
                                     {'id':'B','properties':{'approved_for_use':False},'evidence_id':'TEST',
                                      'quoted_price_id':'H02','installed_cost':'80','annual_maintenance':'0',
                                      'service_life_years':'10'}]}]
    return s

class ComplianceTests(unittest.TestCase):
    def fixture(self):
        p=copy.deepcopy(BASE);p['regulatory_scope']=scope()
        p['evidence'].append({'id':'TEST','source':'synthetic test','locator':'test','status':'synthetic'})
        return p
    def test_missing_review_keeps_estimate_provisional(self):
        r=run(BASE)
        self.assertEqual(r['state'],'E3');self.assertEqual(r['compliance_analysis']['status'],'REVIEW')
        self.assertIsNotNone(r['totals'])
    def test_all_declared_checks_pass(self):
        p=self.fixture();r=assess(p,RULES)
        self.assertEqual(r['status'],'PASS')
        self.assertEqual(r['materials'][0]['candidates'][0]['lifecycle_cost'],'140')
    def test_cheaper_ineligible_material_rejected(self):
        p=self.fixture();p['regulatory_scope']['material_zones'][0]['selected_option_id']='B'
        r=run(p);self.assertEqual(r['state'],'BLOCKED');self.assertIsNone(r['totals'])
    def test_missing_material_price_link_requires_review(self):
        p=self.fixture();p['regulatory_scope']['material_zones'][0]['options'][0]['quoted_price_id']='OTHER'
        self.assertEqual(assess(p,RULES)['status'],'REVIEW')
    def test_failed_mandatory_check_blocks(self):
        p=self.fixture();p['regulatory_scope']['checks'][0]['status']='failed'
        self.assertEqual(run(p)['state'],'BLOCKED')
    def test_unknown_property_requires_review(self):
        p=self.fixture();del p['regulatory_scope']['material_zones'][0]['options'][0]['properties']['approved_for_use']
        self.assertEqual(assess(p,RULES)['status'],'REVIEW')
    def test_nonminimum_eligible_needs_reason(self):
        p=self.fixture();z=p['regulatory_scope']['material_zones'][0]
        z['options'].append({'id':'C','properties':{'approved_for_use':True},'evidence_id':'TEST',
                             'quoted_price_id':'H02','installed_cost':'90','annual_maintenance':'5',
                             'service_life_years':'10'})
        self.assertEqual(assess(p,RULES)['status'],'REVIEW')
        z['economic_deviation_reason']='Test performance preference'
        self.assertEqual(assess(p,RULES)['status'],'PASS')
    def test_new_final_requires_compliance_pass(self):
        p=self.fixture();p['design']['status']='confirmed';p['design']['issues']=[]
        p['estimate_stage']='final_quote';p['budget']='250000';p['responsible_approval']=True
        p['price_review_approved']=True
        self.assertEqual(run(p)['state'],'E5')
        p['regulatory_scope']['material_zones'][0]['technical_approval']=None
        self.assertEqual(run(p)['state'],'E3')
    def test_local_review_cannot_be_waived(self):
        p=self.fixture();review=next(x for x in p['regulatory_scope']['rule_reviews'] if x['rule_id']=='LOCAL-CONSTRUCTION-PC')
        review['applicability']='not_applies';review['rationale']='Test'
        self.assertEqual(assess(p,RULES)['status'],'REVIEW')
    def test_missing_required_zone_is_review(self):
        p=self.fixture();p['regulatory_scope']['required_material_zones'].append('Z2')
        self.assertEqual(assess(p,RULES)['status'],'REVIEW')
    def test_old_schema_reproduces_without_claiming_compliance(self):
        p=copy.deepcopy(BASE);p['schema_version']='2.2.0';del p['regulatory_scope']
        r=run(p);self.assertIsNone(r['compliance_analysis']);self.assertEqual(r['state'],'E3')

if __name__=='__main__':unittest.main()
