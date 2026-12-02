import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_qwen_concise import make,checked,shortest_with_frontiers
from qwen_reasoning_data import score
from train_qwen_concise import encode
class FakeTokenizer:
 eos_token_id=99
 def apply_chat_template(self,messages,**kwargs):return [1,2,3]
 def encode(self,text,**kwargs):return [4,5]
class ConciseTests(unittest.TestCase):
 def test_equal_shortest_paths_stop(self):
  d=dict(start='A',goal='D',edges=[('A','B'),('A','C'),('B','D'),('C','D')]);path,levels=shortest_with_frontiers(d)
  self.assertEqual(path,['A','B','D']);self.assertEqual(len(levels),3)
 def test_frontier_cycles_no_revisit(self):
  p,l=shortest_with_frontiers(dict(start='A',goal='C',edges=[('A','B'),('B','A'),('B','C')]))
  self.assertEqual(l,[['A'],['B'],['C']])
 def test_disconnected_rejected(self):
  self.assertRaises(ValueError,shortest_with_frontiers,dict(start='A',goal='C',edges=[('A','B')]))
 def test_targets_independently_checked(self):
  for f in ['tracking','arithmetic','planning']:
   for s in ['train','development']:
    for i in range(10):checked(make(f,i,s))
 def test_loss_boundary_includes_first_target(self):
  row=make('arithmetic',0,'train');ids,offset=encode(FakeTokenizer(),row)
  self.assertEqual(ids,[1,2,3,4,5,99]);self.assertEqual([i for i in range(len(ids)-1) if i>=offset-1],[2,3,4])
 def test_generated_rationale_is_not_in_prompt(self):
  for f in ['tracking','arithmetic','planning']:
   r=make(f,0,'train');self.assertNotIn(r['rationale'],r['prompt']);self.assertTrue(score(r,'</think>\nAnswer: '+r['answer'],True)['correct'])
if __name__=='__main__':unittest.main()
