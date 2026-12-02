import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from qwen_stopping_pairs import encode
from report_qwen_stopping import compare
class CharTokenizer:
 eos_token_id=9999
 def apply_chat_template(self,messages,**kwargs):return [1,2,3]
 def encode(self,text,**kwargs):return [ord(c) for c in text]
class StoppingTests(unittest.TestCase):
 def row(self,kind):return dict(kind=kind,prompt='Task',reasoning_prefix='<think>\n'+'a'*150,answer='42')
 def test_stop_masks_all_native_reasoning(self):
  ids,offset=encode(CharTokenizer(),self.row('stop'))
  self.assertEqual(offset,3+158);self.assertEqual(ids[offset],ord('\n'));self.assertEqual(ids[-1],9999)
  self.assertEqual(''.join(map(chr,ids[offset:-1])),'\n</think>\n\nAnswer: 42')
 def test_continue_predicts_original_next64_without_eos(self):
  ids,offset=encode(CharTokenizer(),self.row('continue'));self.assertEqual(len(ids)-offset,64)
  self.assertNotIn(9999,ids);self.assertEqual(ids[offset:],[ord('a')]*64)
 def test_closed_or_short_prefix_rejected(self):
  r=self.row('stop');r['reasoning_prefix']+='</think>'
  self.assertRaises(AssertionError,encode,CharTokenizer(),r)
  r['reasoning_prefix']='<think>\na';self.assertRaises(AssertionError,encode,CharTokenizer(),r)
 def test_closed_thinking_runaway_answer_is_still_unfinished(self):
  r=dict(semantic_correct=False,correct=False,tokens=4096,seconds=1.,truncated=True,text='</think>\nAnswer: room,room,room',family='tracking')
  self.assertEqual(compare({'x':r},{'x':r})['adapter']['unfinished'],1)
 def test_prose_has_only_answer_supervision(self):
  ids,offset=encode(CharTokenizer(),dict(kind='prose',prompt='Story',answer='Hi'))
  self.assertEqual(offset,3);self.assertEqual(ids[offset:],[72,105,9999])
if __name__=='__main__':unittest.main()
