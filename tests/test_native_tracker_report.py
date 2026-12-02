import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from report_native_tracker import selected_events
class ReportTests(unittest.TestCase):
 def test_completed_trace(self):
  e={'action':'move','subject':'Alex','target':'hall'}
  self.assertEqual(selected_events({'trace':[{'event':e}]}),[e])
 def test_budget_failure_keeps_only_applied_events(self):
  e={'action':'move','subject':'Alex','target':'hall'}
  rows=[{'kind':'tool','request':{'arguments':{'action':'init'}},'response':{'ok':True}}, {'kind':'tool','request':{'arguments':{'action':'apply','events':[e]}},'response':{'ok':True}}, {'kind':'tool','request':{'arguments':{'action':'apply','events':[e]}},'response':{'ok':False}}]
  self.assertEqual(selected_events({'trace':rows}),[e])
if __name__=='__main__':unittest.main()
