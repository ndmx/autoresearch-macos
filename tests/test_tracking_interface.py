import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from model_tools import Toolbox,CATALOG
from tracking_interface_tasks import build
from tool_eval_tasks import build as old_build
class TrackingInterfaceTests(unittest.TestCase):
 def test_documented_example_executes(self):
  with tempfile.TemporaryDirectory() as d:
   box=Toolbox(Path(d)/'state.db',allowed=['world_state'])
   example=CATALOG['world_state']['example']
   for req in example[:-1]:
    result=box.dispatch(req);self.assertTrue(result['ok'],result)
   self.assertEqual(result['result']['locations']['rope'],example[-1]['answer']);box.close()
 def test_fresh_cases_through_public_tool(self):
  old={r['prompt'] for r in old_build()}
  with tempfile.TemporaryDirectory() as d:
   for row in build():
    self.assertNotIn(row['prompt'],old)
    box=Toolbox(Path(d)/'state.db',session=row['id'],allowed=['world_state'])
    self.assertTrue(box.dispatch(dict(tool='world_state',arguments=dict(action='init',**{k:row[k] for k in ['people','rooms','objects']})))['ok'])
    result=box.dispatch(dict(tool='world_state',arguments=dict(action='apply',events=row['events'])))
    self.assertTrue(result['ok'],result);self.assertEqual(result['result']['locations'][row['objects'][0]],row['expected']);box.close()
 def test_tracker_only_excludes_other_tools(self):
  with tempfile.TemporaryDirectory() as d:
   box=Toolbox(Path(d)/'state.db',allowed=['world_state'])
   self.assertFalse(box.dispatch(dict(tool='route',arguments=dict(mode='solve',edges=[],start='A',goal='A')))['ok']);box.close()
if __name__=='__main__':unittest.main()
