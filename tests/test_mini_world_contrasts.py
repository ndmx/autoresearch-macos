import unittest
from collections import Counter
from pathlib import Path
from scripts.build_mini_world_contrasts import build_training
from scripts.build_mini_world import build


class ContrastTests(unittest.TestCase):
    def test_recipe_reproducible_balanced_and_one_event_per_pair(self):
        original=build()
        train=[r for r in original if r['split']=='train'];dev=[r for r in original if r['split']=='dev']
        rows=build_training(train,dev)
        self.assertEqual(rows,build_training(train,dev))
        self.assertEqual(Counter(r['category'] for r in rows),{'familiar':480,'unknown':240,'carrier_move':240,'drop_vs_carry':240})
        pairs={}
        for r in rows:
            if 'pair_id' in r:pairs.setdefault(r['pair_id'],[]).append(r)
        self.assertEqual(len(pairs),240)
        for a,b in pairs.values():
            self.assertEqual(sum(x!=y for x,y in zip(a['events'],b['events'])),1)
            self.assertEqual(len(a['events']),len(b['events']))
            self.assertNotEqual(a['answer'],b['answer'])
        self.assertEqual(Counter(r['answer'] for r in rows if 'pair_id' in r),{'kitchen':160,'garden':160,'hall':160})
        test_stories={r['story_id'] for r in original if r['split']=='test'}
        self.assertFalse(test_stories & {r['story_id'] for r in rows})
