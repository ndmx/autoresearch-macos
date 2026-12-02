import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from tracker_guided_writer import track,plan,execute,goal_met,deliver,validate_text,sentence
class TrackerWriterTests(unittest.TestCase):
 def setUp(self):self.cases=json.loads((ROOT/'docs/records/tracker-writer-data.json').read_text())['cases']
 def test_all_plans_and_fallbacks_reach_goal(self):
  for c in self.cases:
   s=track(c);self.assertTrue(goal_met(execute(s,plan(s))));d=deliver(c,'Unexpected invented events.');self.assertEqual(d['source'],'deterministic_fallback');self.assertTrue(goal_met(d['final_state']))
 def test_bag_moves_contents_only(self):
  c=[c for c in self.cases if c['family']=='location' and c['id'].startswith('location-0')];self.assertEqual([track(x)['object_room'] for x in c],['attic','porch'])
 def test_empty_jug_cannot_serve(self):
  c=self.cases[0];s=track(c)
  with self.assertRaises(ValueError):validate_text(s,'Mina pours one cup of mango juice for Reed.')
 def test_wrong_recipient_rejected(self):
  s=track(self.cases[1])
  with self.assertRaises(ValueError):validate_text(s,'Mina pours one cup of mango juice for Mina.')
 def test_extra_text_and_duplicate_goals_rejected(self):
  s=track(self.cases[1]);valid=sentence(s,plan(s)[0]);self.assertTrue(goal_met(validate_text(s,valid)[1]))
  for bad in [valid+' Everyone flies away.',valid+' Trailing junk',valid+' '+valid,'']:
   with self.assertRaises(ValueError):validate_text(s,bad)
 def test_borrower_cannot_store_for_owner(self):
  c=next(c for c in self.cases if c['family']=='ownership' and c['branch']==1);s=track(c)
  with self.assertRaises(ValueError):execute(s,[dict(op='store',actor=s['owner'])])
 def test_wrong_room_rejected(self):
  s=track(next(c for c in self.cases if c['family']=='location' and c['branch']==0))
  with self.assertRaises(ValueError):execute(s,[dict(op='retrieve',actor=s['actor'],room='porch')])
 def test_two_tools_needed(self):
  s=track(next(c for c in self.cases if c['family']=='tools' and c['branch']==0))
  with self.assertRaises(ValueError):execute(s,[dict(op='equip',actor=s['actor'],recipient=s['other'])])
 def test_invalid_events_rejected(self):
  c=self.cases[0];c['events']=[dict(op='consume',amount=2)]
  with self.assertRaises(ValueError):track(c)
if __name__=='__main__':unittest.main()
