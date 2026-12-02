import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from qwen_reasoning_data import solve,score,route,make
class ReasoningTests(unittest.TestCase):
 def test_arithmetic_sequential(self):
  r={'family':'arithmetic','spec':{'start':5,'ops':[('add',3),('multiply',4),('subtract',6)]}}
  self.assertEqual(solve(r)[0],'26')
 def test_tracking_latest_event(self):
  r={'family':'tracking','spec':{'initial':{'key':'hall','coin':'office'},'events':[('key','garden'),('coin','hall')],'query':'key'}}
  self.assertEqual(solve(r)[0],'garden')
 def test_route_direction(self):
  self.assertRaises(ValueError,route,[('A','B')],'B','A')
 def test_alternative_shortest_route(self):
  r={'family':'planning','spec':{'edges':[('A','B'),('B','D'),('A','C'),('C','D')],'start':'A','goal':'D'}}
  self.assertTrue(score(r,'Answer: A,C,D',False)['correct'])
  self.assertFalse(score(r,'Answer: A,D',False)['correct'])
 def test_thought_answer_not_counted(self):
  r={'family':'arithmetic','answer':'7'}
  self.assertFalse(score(r,'Answer: 7',True)['correct'])
  self.assertTrue(score(r,'Answer: 9\n</think>\nAnswer: 7',True)['correct'])
 def test_room_casing_is_not_a_logic_error(self):
  self.assertTrue(score({'family':'tracking','answer':'kitchen'},'Answer: KITCHEN',False)['correct'])
 def test_ambiguous_answer_rejected(self):
  self.assertFalse(score({'family':'arithmetic','answer':'7'},'Answer: 7\nAnswer: 9',False)['correct'])
 def test_generated_targets_roundtrip(self):
  for f in ['tracking','arithmetic','planning']:
   for split in ['train','development']:
    for i in range(30):
     r=make(f,i,split);self.assertTrue(score(r,'</think>\nAnswer: '+r['answer'],True)['correct'])
 def test_dataset_disjoint(self):
  p=Path(__file__).resolve().parents[1]/'data/qwen-reasoning-tasks-v1'
  a=json.loads((p/'train.json').read_text());b=json.loads((p/'development.json').read_text())
  self.assertEqual(len(a),2400);self.assertEqual(len(b),24)
  self.assertFalse({x['prompt'] for x in a}&{x['prompt'] for x in b})
if __name__=='__main__':unittest.main()
