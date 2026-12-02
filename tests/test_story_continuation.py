import unittest
import torch
from story_continuation import schedule,tree_digest

class StoryContinuationTests(unittest.TestCase):
    def test_schedule_boundaries(self):
        self.assertAlmostEqual(schedule(0)[0],.05);self.assertAlmostEqual(schedule(63)[0],.25)
        self.assertAlmostEqual(schedule(511)[0],.25);self.assertAlmostEqual(schedule(512)[0],.25)
        self.assertAlmostEqual(schedule(1023)[0],.05)
        self.assertEqual(schedule(1023)[2],0)
        self.assertTrue(all(.05<=schedule(i)[0]<=.25 and schedule(i)[1]==.95 for i in range(1024)))
        with self.assertRaises(ValueError):schedule(1024)
    def test_digest_tracks_dtype_and_values(self):
        a={'x':torch.tensor([1.,2.]),'step':1024};b={'step':1024,'x':a['x'].clone()}
        self.assertEqual(tree_digest(a),tree_digest(b))
        b['x']=b['x'].double();self.assertNotEqual(tree_digest(a),tree_digest(b))
        b={'step':1025,'x':a['x']};self.assertNotEqual(tree_digest(a),tree_digest(b))

if __name__=='__main__':unittest.main()
