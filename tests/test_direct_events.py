import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from direct_events import parse_event,sentence_event,validate_sentence,run_direct
from direct_event_data import events,stories
from model_tools import Toolbox
class DirectTests(unittest.TestCase):
 def test_generated_targets(self):
  for row in events(7,256,True):self.assertEqual(sentence_event(row['sentence'],row['entities']),row['event'])
 def test_wrong_legal_names_rejected(self):
  es=dict(people=['Ari','Aria'],rooms=['hall','hallway'],objects=['cup','red cup'])
  good=sentence_event('Aria moves to the hallway.',es);self.assertEqual(good,dict(action='move',subject='Aria',target='hallway'))
  self.assertFalse(validate_sentence('Aria moves to the hallway.',dict(action='move',subject='Ari',target='hall'),es)['valid'])
  with self.assertRaises(ValueError):sentence_event('Aria does not move to the hallway.',es)
 def test_schema_and_roles(self):
  es=dict(people=['A'],rooms=['hall'],objects=['key'])
  for e in [dict(action='move',subject='key',target='hall'),dict(action='fly',subject='A',target='hall'),dict(action='move',subject='A',target='hall',extra=1)]:
   with self.assertRaises(ValueError):parse_event(json.dumps(e),es)
 def test_wrong_event_never_applied(self):
  t=stories()[0];task={k:t[k] for k in ['people','rooms','objects','sentences','question_object']}
  with tempfile.TemporaryDirectory() as d:
   b=Toolbox(Path(d)/'state.db',allowed=['world_state']);wrong=dict(t['events'][0]);wrong['subject']=t['people'][1]
   result=run_direct(task,lambda _:json.dumps(wrong),b);self.assertEqual(result['status'],'sentence_mismatch');self.assertEqual(b.get('world')['events'],[]);b.close()
 def test_correct_story_and_reference_exclusion(self):
  t=stories()[0];task={k:t[k] for k in ['people','rooms','objects','sentences','question_object']}
  with tempfile.TemporaryDirectory() as d:
   b=Toolbox(Path(d)/'state.db',allowed=['world_state']);it=iter(t['events']);r=run_direct(task,lambda _:json.dumps(next(it)),b);self.assertEqual(r['answer'],t['expected']);b.close()
  with self.assertRaises(ValueError):run_direct(t,None,None)
 def test_dev_heldout_disjoint(self):
  dev=events(1101,32);test=events(1102,64,exclude=[x['prompt'] for x in dev]);self.assertFalse({x['prompt'] for x in dev}&{x['prompt'] for x in test})
if __name__=='__main__':unittest.main()
