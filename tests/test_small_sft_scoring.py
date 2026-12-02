import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from report_small_sft import instruction_correct
class InstructionScoringTests(unittest.TestCase):
 def test_json_key_order_is_not_an_error(self):
  self.assertTrue(instruction_correct(dict(category='3',answer='{"first":"a","last":"b"}',completion='{"last":"b", "first":"a"}')))
 def test_json_extra_output_or_fields_fail(self):
  for text in ['Here is the answer: {"first":"a","last":"b"}','{"first":"a","last":"b","extra":true}']:
   self.assertFalse(instruction_correct(dict(category='3',answer='{"first":"a","last":"b"}',completion=text)))
 def test_numeric_answer_cannot_hide_in_explanation(self):
  self.assertFalse(instruction_correct(dict(category='2',answer='3',completion='There are 3 words.')))
 def test_normalized_whitespace_is_allowed(self):
  self.assertTrue(instruction_correct(dict(category='1',answer='apple, book, cup',completion=' apple,  book, cup\n')))
if __name__=='__main__':unittest.main()
