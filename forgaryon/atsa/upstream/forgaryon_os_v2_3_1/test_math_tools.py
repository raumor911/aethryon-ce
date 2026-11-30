import unittest
from math_tools import cashflow,electrical,backtest
from engine import Invalid
class Tests(unittest.TestCase):
 def test_cash(self):self.assertEqual(cashflow([{'id':'1','inflow':'50','outflow':'100','rate':'.02'},{'id':'2','inflow':'100','outflow':'20','rate':'.02'}])['finance'],'1.00')
 def test_electrical(self):
  r=electrical([{'kw':'3','count':'1','hours_per_day':'8','duty_cycle':'.5','simultaneity':'1'},{'kw':'.2','count':'1','hours_per_day':'24','duty_cycle':'.4','simultaneity':'1'}]);self.assertEqual(r['daily_kwh'],'13.92');self.assertEqual(r['connected_kw'],'3.2')
 def test_factor(self):
  with self.assertRaises(Invalid):electrical([{'kw':'1','count':'1','hours_per_day':'25','duty_cycle':'1','simultaneity':'1'}])
 def test_backtest(self):
  r=backtest([{'project_id':'a','reference':'100','estimate':'105','comparable':True},{'project_id':'b','reference':'100','estimate':'90','comparable':True}]);self.assertEqual(r['within_5pct'],1);self.assertEqual(r['median_absolute_error'],'0.075')
 def test_duplicate(self):
  with self.assertRaises(Invalid):backtest([{'project_id':'a'},{'project_id':'a'}])
 def test_unreconciled(self):
  with self.assertRaises(Invalid):backtest([{'project_id':'a','comparable':False}])
