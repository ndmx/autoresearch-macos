import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from diagnose_tracker_model import score
class DiagnosticTests(unittest.TestCase):
 def test_native_thinking_separation(self):
  self.assertTrue(score('<think>checking</think>\n{"choice":3}',3,True)['correct'])
  self.assertEqual(score('<think>still working {"choice":3}',3,True)['status'],'unfinished_thinking')
 def test_strict_choice_and_wrong_answer(self):
  self.assertFalse(score('{"choice":"3"}',3,False)['correct'])
  self.assertFalse(score('{"choice":2}',3,False)['correct'])
  self.assertFalse(score('Answer: {"choice":3}',3,False)['correct'])
if __name__=='__main__':unittest.main()
