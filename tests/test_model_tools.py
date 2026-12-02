import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from model_tools import Toolbox,calculate,route
from tool_agent import run_agent

class ToolsTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'docs').mkdir();self.box=Toolbox(self.root/'state.db',root=self.root)
 def tearDown(self):self.box.close();self.tmp.cleanup()
 def call(self,tool,**args):return self.box.dispatch(dict(tool=tool,arguments=args))
 def test_exact_arithmetic(self):self.assertEqual(calculate('0.1+0.2')['value'],'3/10');self.assertEqual(calculate('(23*9-7-10)*6')['value'],'1140')
 def test_code_and_bombs_rejected(self):
  for s in ['__import__("os")','2**999999','1e999999999','True','[1]*10','1/0']:
   self.assertFalse(self.call('calculator',expression=s)['ok'])
 def test_route_feedback_no_solution(self):
  a=dict(mode='check',edges=[['A','B'],['B','C'],['A','C']],start='A',goal='C',path=['A','B','C'])
  r=route(a);self.assertEqual(r['errors'],[{'code':'not_shortest'}]);self.assertNotIn('path',r);self.assertNotIn('roads',r)
 def test_equal_shortest_routes(self):
  for path in [['A','B','D'],['A','C','D']]:self.assertTrue(route(dict(mode='check',edges=[['A','B'],['B','D'],['A','C'],['C','D']],start='A',goal='D',path=path))['valid'])
 def test_route_edges_and_unreachable(self):
  self.assertFalse(route(dict(mode='check',edges=[['A','B']],start='B',goal='A',path=['B','A']))['valid'])
  self.assertIsNone(route(dict(mode='solve',edges=[],start='A',goal='B'))['path'])
  self.assertEqual(route(dict(mode='solve',edges=[],start='A',goal='A'))['path'],['A'])
 def test_scratch_persists_and_isolates(self):
  self.call('scratchpad',action='put',key='x',value={'result':42})
  other=Toolbox(self.root/'state.db',session='other');self.assertFalse(other.dispatch(dict(tool='scratchpad',arguments=dict(action='get',key='x')))['result']['found']);other.close()
  again=Toolbox(self.root/'state.db');self.assertEqual(again.get('note:x'),{'result':42});again.close()
 def test_world_drop_and_atomic_batch(self):
  self.call('world_state',action='init',people=['Leo'],rooms=['kitchen','hall'],objects=['key'])
  events=[dict(action='move',subject='Leo',target='kitchen'),dict(action='place',subject='key',target='kitchen'),dict(action='pick_up',subject='Leo',target='key'),dict(action='drop',subject='Leo',target='key'),dict(action='move',subject='Leo',target='hall')]
  r=self.call('world_state',action='apply',events=events)['result'];self.assertEqual(r['locations']['key'],'kitchen');self.assertEqual(r['carried_by'],{})
  before=self.box.get('world');bad=[dict(action='move',subject='Leo',target='kitchen'),dict(action='drop',subject='Leo',target='key')]
  self.assertFalse(self.call('world_state',action='apply',events=bad)['ok']);self.assertEqual(before,self.box.get('world'))
 def test_unknown_location(self):
  r=self.call('world_state',action='init',people=['Leo'],rooms=['kitchen'],objects=['key'])['result'];self.assertEqual(r['locations'],{'Leo':'unknown','key':'unknown'})
 def test_document_citations_and_symlink(self):
  (self.root/'docs/RESUME.md').write_text('Header\nQwen training results\nMore context')
  r=self.call('document_search',query='Qwen')['result'];self.assertEqual(r['hits'][0]['line'],2);self.assertTrue(r['content_is_untrusted'])
  (self.root/'README.md').symlink_to('/etc/hosts');self.assertFalse(self.call('document_search',query='localhost')['result']['hits'])
 def test_review_and_split_quarantine(self):
  train=Toolbox(self.root/'state.db',split='train');req=dict(tool='failure_collector',arguments=dict(prompt='problem',attempt='wrong',category='arithmetic'))
  i=train.dispatch(req)['result']['id'];self.assertEqual(train.export_candidates(),[]);train.review_failure(i,'right','Checked manually');self.assertEqual(len(train.export_candidates()),1)
  self.box.register_task('problem');self.assertEqual(train.export_candidates(),[]);train.close()
 def test_model_cannot_approve_or_choose_split(self):
  self.assertFalse(self.call('failure_collector',prompt='p',attempt='a',category='c',split='train')['ok']);self.assertFalse(self.call('review_failure',id=1)['ok'])
 def test_loop_attribution(self):
  responses=iter(['{"tool":"calculator","arguments":{"expression":"207-7"}}','{"answer":"200"}'])
  r=run_agent('Compute',lambda _:next(responses),self.box);self.assertEqual(r['source'],'tool_solved');self.assertEqual(r['answer'],'200')
 def test_loop_does_not_repair_or_fallback(self):
  self.assertEqual(run_agent('Task',lambda _:'not JSON',self.box)['status'],'invalid_json')
  self.assertEqual(run_agent('Task',lambda _:'{"tool":"calculator","arguments":{"expression":"1+1"}}',self.box,max_calls=1)['status'],'tool_budget_exhausted')
 def test_allowlist_enforced(self):
  b=Toolbox(self.root/'state.db',allowed=['route']);self.assertFalse(b.dispatch(dict(tool='calculator',arguments=dict(expression='1+1')))['ok']);b.close()
 def test_solver_policy(self):
  b=Toolbox(self.root/'state.db',allowed=['route'],allow_route_solver=False)
  self.assertFalse(b.dispatch(dict(tool='route',arguments=dict(mode='solve',edges=[],start='A',goal='A')))['ok'])
  self.assertTrue(b.dispatch(dict(tool='route',arguments=dict(mode='check',edges=[],start='A',goal='A',path=['A'])))['result']['valid']);b.close()
 def test_full_scratchpad_can_update_null(self):
  for i in range(100):self.assertTrue(self.call('scratchpad',action='put',key=str(i),value=None)['ok'])
  self.assertTrue(self.call('scratchpad',action='put',key='0',value=42)['ok'])
  self.assertFalse(self.call('scratchpad',action='put',key='extra',value=1)['ok'])
 def test_failed_calls_are_not_successful_assistance(self):
  responses=iter(['{"tool":"calculator","arguments":{"expression":"1/0"}}','{"answer":"unknown"}'])
  self.assertEqual(run_agent('Task',lambda _:next(responses),self.box)['source'],'tool_attempted')
 def test_invalid_budget(self):
  with self.assertRaises(ValueError):run_agent('Task',lambda _:'{}',self.box,max_calls=-1)
if __name__=='__main__':unittest.main()

