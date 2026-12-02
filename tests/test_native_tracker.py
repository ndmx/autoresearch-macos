import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from native_final import extract_final
from native_tracker_tasks import build
from guided_tracker_tasks import build as prior
from tracking_interface_tasks import build as older
class NativeTests(unittest.TestCase):
 def test_final_boundary(self):
  self.assertEqual(extract_final('<think>work</think>\n{"choice":2}',True),'{"choice":2}')
  with self.assertRaises(ValueError):extract_final('<think>unfinished {"choice":2}',True)
  self.assertEqual(extract_final('{"choice":"2"}',False),'{"choice":"2"}')
 def test_fresh_and_complete(self):
  seen={json.dumps(x['events']) for x in prior()+older()};rows=build()
  self.assertEqual(len(rows),20);self.assertEqual(sum(len(x['events']) for x in rows),165)
  self.assertEqual({e['action'] for x in rows for e in x['events']},{'move','place','pick_up','drop'})
  for x in rows:self.assertNotIn(json.dumps(x['events']),seen)
if __name__=='__main__':unittest.main()
