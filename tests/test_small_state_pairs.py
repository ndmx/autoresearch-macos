import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_small_state_pairs import pair,replay
from report_small_state_pairs import pair_metrics
class StatePairsTests(unittest.TestCase):
 def test_no_liquid_from_empty_jug(self):
  with self.assertRaises(AssertionError):replay(dict(amount=0),[('pour',None)])
  self.assertTrue(replay(dict(amount=0),[('refill',None),('pour',None)])['served'])
 def test_bag_contents_move_but_adjacent_object_stays(self):
  rows=pair('location','A','B','book','hall','study','p');self.assertEqual([r['final_state']['object_room'] for r in rows],['hall','study'])
  with self.assertRaises(AssertionError):replay(rows[0]['initial_state'],[('retrieve','study')])
 def test_borrowed_item_must_reach_owner(self):
  with self.assertRaises(AssertionError):replay(dict(owner='B',holder='A'),[('store','B')])
  self.assertTrue(replay(dict(owner='B',holder='A'),[('return','B'),('store','B')])['stored'])
 def test_one_tool_cannot_equip_two(self):
  with self.assertRaises(AssertionError):replay(dict(tools=1),[('assign_tools',None)])
  self.assertEqual(replay(dict(tools=1),[('fetch_tool',None),('assign_tools',None)])['tools'],0)
 def test_each_family_has_distinct_valid_plans(self):
  for f,item in [('supply','water'),('location','book'),('ownership','ruler'),('tools','brush')]:
   rows=pair(f,'A','B',item,'hall','study','p');self.assertNotEqual(rows[0]['answer'],rows[1]['answer'])
 def test_pair_requires_both_branches_and_distinct_answers(self):
  rows=[dict(id=str(i),pair_id='p',branch=i,family='supply',completion='Refill first.' if i==0 else 'Pour remaining juice.') for i in range(2)];rv=[dict(id=str(i),state_correct=True) for i in range(2)]
  self.assertEqual(pair_metrics(rows,rv)['pairs_correct'],1);rv[1]['state_correct']=False;self.assertEqual(pair_metrics(rows,rv)['pairs_correct'],0);rv[1]['state_correct']=True;rows[1]['completion']=rows[0]['completion'];self.assertEqual(pair_metrics(rows,rv)['pairs_correct'],0)
 def test_duplicate_branch_rejected(self):
  rows=[dict(id=str(i),pair_id='p',branch=0,family='supply',completion=str(i)) for i in range(2)]
  with self.assertRaises(AssertionError):pair_metrics(rows,[dict(id=str(i),state_correct=True) for i in range(2)])
if __name__=='__main__':unittest.main()
