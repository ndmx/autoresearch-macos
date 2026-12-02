import random
import unittest
from scripts.build_story_scale import near_unique,complete_records,acceptable

class StoryScaleTests(unittest.TestCase):
    def test_partial_records_discarded(self):
        self.assertEqual(complete_records(b'partial<|endoftext|>complete<|endoftext|>tail'),['complete'])
    def test_prefix_join_agrees_with_brute_force(self):
        rng=random.Random(123);sets=[]
        for _ in range(100):
            base=set(rng.sample(range(70),rng.randint(10,40)))
            sets.extend([base,base|set(rng.sample(range(70),2)),set(base)])
        actual,_=near_unique(sets);expected=[]
        for i,s in enumerate(sets):
            if not any(5*len(s&sets[j])>=4*len(s|sets[j]) for j in expected):expected.append(i)
        self.assertEqual(actual,expected)
    def test_protected_evaluation_not_admitted(self):
        keep,rejected=near_unique([set(range(20)),set(range(19)),set(range(50,80))],1)
        self.assertEqual(keep,[0,2]);self.assertEqual(rejected,[(1,0)])
    def test_repetition_rejected(self):
        self.assertEqual(acceptable(('One little bird loved to sing. '*15).strip()),'repetition')
