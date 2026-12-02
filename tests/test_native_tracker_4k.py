import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from native_tracker_4k_tasks import build
from native_tracker_tasks import build as prior
from guided_tracker_tasks import build as older
from tracking_interface_tasks import build as oldest
class FourKTests(unittest.TestCase):
 def test_fresh_cases(self):
  old={json.dumps(x['events']) for x in prior()+older()+oldest()};rows=build()
  self.assertEqual(len(rows),20);self.assertEqual(len({json.dumps(x['events']) for x in rows}),20)
  self.assertEqual(sum(len(x['events']) for x in rows),165)
  for x in rows:self.assertNotIn(json.dumps(x['events']),old)
if __name__=='__main__':unittest.main()
