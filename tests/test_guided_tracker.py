import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from guided_tracker import run_guided
from guided_tracker_tasks import build
from tracking_interface_tasks import build as previous
from model_tools import Toolbox
class GuidedTests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.box=Toolbox(Path(self.tmp.name)/'state.db',allowed=['world_state'])
 def tearDown(self):self.box.close();self.tmp.cleanup()
 def task(self):return {k:build()[0][k] for k in ['people','rooms','objects','sentences','question_object']}
 def test_full_workflow_with_stub_interpreter(self):
  row=build()[0];events=iter(row['events'])
  def generate(messages):
   options=json.loads(messages[-1]['content'])['options'];expected=next(events)
   return json.dumps({'choice':int(next(k for k,v in options.items() if v==expected))})
  r=run_guided(self.task(),generate,self.box);self.assertEqual(r['answer'],row['expected']);self.assertEqual(r['source'],'simulator_from_model_selected_events')
 def test_invalid_choice_stops_without_event(self):
  for output in ['not json','{"choice":999}','{"choice":true}']:
   b=Toolbox(Path(self.tmp.name)/'state.db',session=str(len(output)),allowed=['world_state'])
   r=run_guided(self.task(),lambda _:output,b);self.assertEqual(r['status'],'invalid_choice');self.assertIsNone(r['answer']);self.assertEqual(b.get('world')['events'],[]);b.close()
 def test_abstention_is_not_answer(self):
  r=run_guided(self.task(),lambda _:'{"choice":-1}',self.box);self.assertEqual(r['status'],'no_matching_event');self.assertIsNone(r['answer'])
 def test_reference_events_rejected(self):
  task=self.task();task['events']=build()[0]['events']
  with self.assertRaises(ValueError):run_guided(task,lambda _:'{}',self.box)
 def test_fresh_sequences(self):
  old={json.dumps(r['events']) for r in previous()}
  rows=build();self.assertEqual(len(rows),20)
  for r in rows:self.assertNotIn(json.dumps(r['events']),old)
 def test_legal_but_wrong_event_is_not_replaced_by_reference(self):
  task={'people':['Alex'],'rooms':['hall','garden'],'objects':['key'],'sentences':['The key is in the hall.'],'question_object':'key'}
  def wrong(messages):
   options=json.loads(messages[-1]['content'])['options']
   return json.dumps({'choice':int(next(k for k,v in options.items() if v=={'action':'move','subject':'Alex','target':'garden'}))})
  result=run_guided(task,wrong,self.box)
  self.assertEqual(result['status'],'completed');self.assertEqual(result['answer'],'unknown')
if __name__=='__main__':unittest.main()

