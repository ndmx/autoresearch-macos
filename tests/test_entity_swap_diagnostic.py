import unittest
import entity_swap_diagnostic as d

class SwapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=d.build()
    def test_grid_unique_balanced(self):
        self.assertEqual(len(self.rows),5280)
        self.assertEqual(len({r['id'] for r in self.rows}),5280)
        for r in self.rows:
            self.assertIn(r['expected'].split()[1],r['story'])
            self.assertIn(r['expected'].split()[2],r['story'])
        self.assertEqual(self.rows,d.build())
    def test_perfect_predictions_no_flips(self):
        p={r['id']+':0':r['expected'] for r in self.rows};s=d.summarize(self.rows,p)
        self.assertTrue(all(t['behavior']=='all_correct' for t in s['templates'].values()))
        self.assertTrue(all(v['mixed_correctness']==0 for f in s['swaps'].values() for v in f.values()))
    def test_name_specific_error_produces_actor_flips(self):
        p={r['id']+':0':('place Maya hall' if r['action']=='pick_up' and r['actor']=='Maya' else r['expected']) for r in self.rows}
        s=d.summarize(self.rows,p)
        self.assertGreater(s['swaps']['actor']['syntax']['mixed_correctness'],0)
        self.assertEqual(s['swaps']['schema_order']['syntax']['mixed_correctness'],0)
        self.assertEqual(s['templates']['syntax/pick_up/0']['behavior'],'mixed')

if __name__=='__main__':unittest.main()
