import unittest
import torch
from story_decoding import nucleus_distribution,rng_for,repetition

class DecodingTests(unittest.TestCase):
    def test_crossing_and_tail(self):
        ids,p=nucleus_distribution(torch.tensor([.6,.25,.1,.05]).log(),.8)
        self.assertEqual(ids.tolist(),[0,1]);self.assertAlmostEqual(p.sum().item(),1.)
        self.assertAlmostEqual(p[0].item(),.6/.85,places=6)
    def test_full_and_small(self):
        z=torch.tensor([1.,2.,3.])
        ids,p=nucleus_distribution(z,1.);self.assertEqual(set(ids.tolist()),{0,1,2})
        ids,p=nucleus_distribution(z,.01);self.assertEqual(ids.tolist(),[2]);self.assertEqual(p.tolist(),[1.])
    def test_independent_oracle(self):
        g=torch.Generator().manual_seed(7)
        for _ in range(30):
            z=torch.randn(17,generator=g);cut=.1+.8*torch.rand(1,generator=g).item()
            ids,p=nucleus_distribution(z,cut);probs=torch.softmax(z.double(),0).tolist()
            ordered=sorted(range(len(probs)),key=lambda i:(-probs[i],i));total=0.;expected=[]
            for i in ordered:
                expected.append(i);total+=probs[i]
                if total>=cut:break
            self.assertEqual(ids.tolist(),expected)
    def test_seed_and_metrics(self):
        p=torch.ones(20)
        self.assertTrue(torch.equal(torch.multinomial(p,30,True,generator=rng_for(101,2)),torch.multinomial(p,30,True,generator=rng_for(101,2))))
        self.assertNotEqual(rng_for(101,2).initial_seed(),rng_for(101,3).initial_seed())
        self.assertEqual(repetition('one two three four one two three four')['repeat_fraction'],.2)
        self.assertEqual(repetition('a b')['repeat_fraction'],0.)
    @unittest.skipUnless(torch.backends.mps.is_available(),'MPS required')
    def test_mps_cpu_conversion(self):
        ids,p=nucleus_distribution(torch.tensor([2.,1.,0.],device='mps'))
        self.assertEqual(p.device.type,'cpu');self.assertEqual(p.dtype,torch.float64)
        self.assertEqual(ids.tolist(),[0,1])

    def test_invalid(self):
        for p in (0,1.1):
            with self.assertRaises(ValueError):nucleus_distribution(torch.ones(2),p)
        with self.assertRaises(ValueError):nucleus_distribution(torch.tensor([float('nan')]))

if __name__=='__main__':unittest.main()
