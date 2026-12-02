import unittest
from types import SimpleNamespace
import torch
from scripts.watch_learning import generate


class ToyModel:
    config = SimpleNamespace(sequence_len=20)
    def __init__(self):
        self.inputs = []
    def __call__(self, x):
        self.inputs.append(x.tolist()[0])
        logits = torch.zeros(1, x.shape[1], 3)
        logits[0, -1, (int(x[0, -1])+1)%3] = 2
        return logits


class WatchLearningTests(unittest.TestCase):
    def test_replay_is_seeded_and_consumes_its_own_tokens(self):
        a=ToyModel();first,probs=generate(a,[0], 'cpu',count=8,seed=17)
        b=ToyModel();second,_=generate(b,[0], 'cpu',count=8,seed=17)
        self.assertEqual(first,second)
        self.assertEqual(a.inputs,[[0]+first[:i] for i in range(8)])
        self.assertTrue(torch.allclose(probs,torch.softmax(torch.tensor([0.,2.,0.]),0)))

    def test_context_and_temperature_rejected_before_inference(self):
        model=ToyModel()
        for kwargs in [{'count':21},{'temperature':0},{'temperature':float('nan')}]:
            with self.assertRaises(ValueError):generate(model,[0],'cpu',**kwargs)
        self.assertEqual(model.inputs,[])

    def test_nonfinite_predictions_rejected(self):
        class Invalid(ToyModel):
            def __call__(self,x):return torch.full((1,x.shape[1],3),float('nan'))
        with self.assertRaisesRegex(ValueError,'Nonfinite'):generate(Invalid(),[0],'cpu',count=1)

if __name__ == '__main__':unittest.main()
