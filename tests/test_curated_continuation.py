import unittest
import torch
from scripts.continue_curated_tracking import equal_tree,close_tree,verify_parent
from pathlib import Path
import tempfile,json
from run_support import file_digest

class ContinuationTests(unittest.TestCase):
    def test_recursive_state_comparison(self):
        state={'weights':torch.tensor([1.,2.]),'rng':(3,[4,5])}
        self.assertTrue(equal_tree(state,{'weights':torch.tensor([1.,2.]),'rng':(3,[4,5])}))
        self.assertFalse(equal_tree(state,{'weights':torch.tensor([1.,3.]),'rng':(3,[4,5])}))
        self.assertFalse(equal_tree(state,{'weights':torch.tensor([1.,2.]),'rng':(3,[4,6])}))

    def test_numerical_tolerance_does_not_hide_large_changes(self):
        a={'x':torch.tensor([0.])}
        self.assertTrue(close_tree(a,{'x':torch.tensor([1e-9])},1e-7))
        self.assertFalse(close_tree(a,{'x':torch.tensor([1e-5])},1e-7))
        self.assertFalse(close_tree({'step':2},{'step':3},1e-7))

    def test_parent_mutation_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory);c=dict(arm='curated',seed=42,smoke=False,steps=2000,seconds=180)
            (p/'config.json').write_text(json.dumps(c));(p/'checkpoint').write_text('original')
            meta=dict(status='completed',files_sha256={'config.json':file_digest(p/'config.json')},outputs_sha256={'checkpoint':file_digest(p/'checkpoint')})
            (p/'run.json').write_text(json.dumps(meta));verify_parent(p,42)
            (p/'checkpoint').write_text('changed')
            with self.assertRaises(ValueError):verify_parent(p,42)

    def test_wrong_arm_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory);(p/'config.json').write_text(json.dumps(dict(arm='hybrid',seed=42,smoke=False,steps=2000,seconds=180)))
            (p/'run.json').write_text(json.dumps(dict(status='completed')))
            with self.assertRaises(ValueError):verify_parent(p,42)

if __name__=='__main__':unittest.main()
