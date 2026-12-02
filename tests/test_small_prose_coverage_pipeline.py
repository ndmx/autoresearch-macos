"""A failed or duplicate pipeline must not start another GPU phase."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('coverage_pipeline',ROOT/'scripts/run_small_prose_coverage.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class PipelineTests(unittest.TestCase):
 def setup_root(self,path):
  root=Path(path);(root/'docs/records').mkdir(parents=True);(root/'runs').mkdir();(root/'docs/records/small-prose-coverage-smoke.json').write_text('{"status":"completed"}');return root
 def test_failure_never_starts_evaluation(self):
  with tempfile.TemporaryDirectory() as path:
   root=self.setup_root(path)
   with patch.object(module,'ROOT',root),patch.object(module.subprocess,'run',side_effect=RuntimeError('memory cap')) as call:
    with self.assertRaises(RuntimeError):module.main()
   self.assertEqual(call.call_count,1);record=json.loads((root/'docs/records/small-prose-coverage-pipeline.json').read_text());self.assertEqual(record['status'],'failed');self.assertEqual(record['completed_phases'],[])
 def test_completion_requires_story_review(self):
  with tempfile.TemporaryDirectory() as path:
   root=self.setup_root(path)
   with patch.object(module,'ROOT',root),patch.object(module.subprocess,'run') as call:module.main()
   self.assertEqual(call.call_count,3);record=json.loads((root/'docs/records/small-prose-coverage-pipeline.json').read_text());self.assertEqual(record['status'],'awaiting_story_review');self.assertEqual(record['completed_phases'],['training','evaluation','scoring'])
 def test_duplicate_starts_no_process(self):
  with tempfile.TemporaryDirectory() as path:
   root=self.setup_root(path);(root/'docs/records/small-prose-coverage-pipeline.json').write_text('{"status":"running"}')
   with patch.object(module,'ROOT',root),patch.object(module.subprocess,'run') as call:
    with self.assertRaises(FileExistsError):module.main()
   call.assert_not_called()
if __name__=='__main__':unittest.main()
