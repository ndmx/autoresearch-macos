import io
import unittest
import torch
from mini_world_data import shuffled_batches
from training_continuation import StatefulBatches, capture, restore


class ContinuationTests(unittest.TestCase):
    def setUp(self):self.examples=[{'id':str(i),'value':i/10} for i in range(11)]

    def test_batch_stream_matches_old_and_resumes_across_epoch(self):
        new=StatefulBatches(self.examples,4,42);old=shuffled_batches(self.examples,4,42)
        for _ in range(8):self.assertEqual(next(new),next(old))
        saved=new.state_dict();resumed=StatefulBatches(self.examples,4,999);resumed.load_state_dict(saved)
        for _ in range(10):self.assertEqual(next(new),next(resumed))
        with self.assertRaises(ValueError):StatefulBatches(self.examples[::-1],4,42).load_state_dict(saved)

    def test_serialized_resume_matches_uninterrupted_weights_adam_and_rng(self):
        torch.manual_seed(42)
        model=torch.nn.Sequential(torch.nn.Linear(1,8),torch.nn.Dropout(.2),torch.nn.Linear(8,1))
        optimizer=torch.optim.AdamW(model.parameters(),lr=.01)
        batches=StatefulBatches(self.examples,4,42)
        def update(m,o,b):
            x=torch.tensor([[r['value']] for r in next(b)])
            o.zero_grad();loss=((m(x)-x*2)**2).mean();loss.backward();o.step()
            return loss.item()
        for _ in range(4):update(model,optimizer,batches)
        state=capture(model,optimizer,batches,'same',4,16,'cpu')
        buffer=io.BytesIO();torch.save(state,buffer);buffer.seek(0)
        expected=[update(model,optimizer,batches) for _ in range(7)]
        expected_rng=torch.rand(5)
        m=torch.nn.Sequential(torch.nn.Linear(1,8),torch.nn.Dropout(.2),torch.nn.Linear(8,1))
        o=torch.optim.AdamW(m.parameters(),lr=.01);b=StatefulBatches(self.examples,4,42)
        loaded=torch.load(buffer,weights_only=True)
        self.assertEqual(restore(loaded,m,o,b,'same','cpu'),(4,16))
        self.assertEqual([update(m,o,b) for _ in range(7)],expected)
        for key,value in model.state_dict().items():self.assertTrue(torch.equal(value,m.state_dict()[key]))
        for key,value in optimizer.state_dict()['state'].items():
            for name,tensor in value.items():self.assertTrue(torch.equal(tensor,o.state_dict()['state'][key][name]))
        self.assertTrue(torch.equal(torch.rand(5),expected_rng))
        self.assertEqual(b.state_dict(),batches.state_dict())
        with self.assertRaises(ValueError):restore(loaded,m,o,b,'different','cpu')
        with self.assertRaises(ValueError):restore({'model_state_dict':{}},m,o,b,'same','cpu')
