import unittest
from decimal import Decimal
from test_core import calc


class Communication(unittest.TestCase):
    def test_organizational_weights(self):
        for name,keys in [('ANANKE','D C T I R V'),('HEPHAESTUS_CE','C I A P T G K')]:
            self.assertEqual(calc('index',name=name,components=dict.fromkeys(keys.split(),100)),'100')

    def test_tei_no_compensation(self):
        args=dict(AR=100,TS=100,CR=100,CA=100,SV=100,FR=100,PC=100,nox='.25',elytherion_score=100)
        v=calc('tyche',**args)
        self.assertEqual(v['TEI'],'100');self.assertEqual(v['NPE'],'75')
        args['AR']=54
        self.assertLessEqual(Decimal(calc('tyche',**args)['TEI']),64)

    def test_dcri_no_certification_by_average(self):
        args=dict.fromkeys('IAS TAS PRI EDS OTS OS CIV_A CFI ETI NFS CTAAS CRS OCS CI'.split(),100)
        args['CLS']=0
        v=calc('dcri',**args)
        self.assertEqual(v['DCRI'],'100')
        self.assertEqual(v['certification'],'not_assessed')
        args['CRS']=59
        self.assertFalse(calc('dcri',**args)['numeric_eligibility'])

    def test_civ_target_is_not_maximize_raw(self):
        self.assertEqual(calc('civ_fit',raw='.25',target='.25'),'100')
        self.assertEqual(calc('civ_fit',raw=1,target='.25'),'0')

    def test_frequency_zero_exposure(self):
        self.assertEqual(calc('frequency',exposures=0,k=1,optimum=3,saturation='.5'),'0')

    def test_execution_and_resilience(self):
        self.assertEqual(calc('execution_convergence',commercial_convergence=80,hephaestus=50,sensitivity='.5'),'60')
        v=calc('resilience_impact',initial_impact=100,ananke=80,stabilization_time=0,decay='.1')
        self.assertEqual(v,{'ANANKE_adjusted':'80','impact_unadjusted':'20'})

    def test_sources_empty_in_unsupported_ias(self):
        with self.assertRaises(KeyError):calc('index',name='IAS',components={})
