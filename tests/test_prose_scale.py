import random
import unittest
from prose_scale import ProtectedIndex,hashed_shingles,model_config

class ProseScaleTests(unittest.TestCase):
    def test_prefix_index_matches_brute_force(self):
        rng=random.Random(42);texts=[' '.join(rng.choices([f'w{i}' for i in range(80)],k=100)) for _ in range(10)]
        idx=ProtectedIndex(texts)
        probes=texts+[' '.join(t.split()[:50]+['changed']+t.split()[51:]) for t in texts]+[' '.join(rng.choices(['x','y','z'],k=100))]
        for t in probes:
            s=hashed_shingles(t);expected=any(5*len(s&o)>=4*len(s|o) for o in idx.sets)
            self.assertEqual(idx.overlaps(t),expected)
    def test_case_punctuation_overlap(self):
        t='Maya carried the little red ball into the sunny garden and gave it to Leo.'
        self.assertTrue(ProtectedIndex([t]).overlaps(t.upper().replace('.','!')))
    def test_same_depth_context_and_different_width(self):
        a,b=model_config('small'),model_config('large')
        self.assertEqual(a.n_layer,b.n_layer);self.assertEqual(a.sequence_len,b.sequence_len)
        self.assertEqual(a.n_embd,192);self.assertEqual(b.n_embd,384)
        with self.assertRaises(ValueError):model_config('unknown')

if __name__=='__main__':unittest.main()
