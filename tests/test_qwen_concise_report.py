import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from report_qwen_concise import compare

def row(correct,tokens,strict=None):
 return dict(semantic_correct=correct,correct=correct if strict is None else strict,tokens=tokens,seconds=1.,truncated=False,text='</think>\nAnswer: A',family='planning')
class ComparisonTests(unittest.TestCase):
 def test_format_fix_does_not_count_as_semantic_gain(self):
  result=compare({'x':row(True,100,False)},{'x':row(True,40)})
  self.assertEqual(result['fixes'],[]);self.assertEqual(result['parent']['strict_correct'],0)
  self.assertEqual(result['matched_median_token_reduction'],.6)
 def test_speed_gate_uses_only_mutually_correct_cases(self):
  result=compare({'a':row(True,100),'b':row(True,300),'c':row(False,4096)}, {'a':row(True,50),'b':row(False,5),'c':row(True,30)})
  self.assertEqual(result['matched_correct'],1);self.assertEqual(result['matched_median_token_reduction'],.5)
  self.assertEqual(result['regressions'],['b']);self.assertEqual(result['fixes'],['c'])
 def test_no_matched_correct_has_no_speed_claim(self):
  self.assertIsNone(compare({'a':row(False,100)},{'a':row(True,5)})['matched_median_token_reduction'])
if __name__=='__main__':unittest.main()
