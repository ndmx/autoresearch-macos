import unittest
import torch
from embedding_precision import configure,embeddings,after_audit

class Fake(torch.nn.Module):
    def __init__(self):
        super().__init__();self.transformer=torch.nn.Module();self.transformer.wte=torch.nn.Embedding(2,2);self.value_embeds=torch.nn.ModuleDict({'1':torch.nn.Embedding(2,2)})

class PrecisionTests(unittest.TestCase):
    def test_lossless_promotion_and_reload(self):
        m=Fake();configure(m,'bf16');old={n:p.float().clone() for n,p in embeddings(m).items()};configure(m,'fp32')
        for n,p in embeddings(m).items():self.assertTrue(torch.equal(old[n],p));self.assertEqual(p.dtype,torch.float32)
        with torch.no_grad():m.transformer.wte.weight.add_(.00001)
        state=m.state_dict();r=Fake();configure(r,'fp32');r.load_state_dict(state)
        self.assertTrue(torch.equal(m.transformer.wte.weight,r.transformer.wte.weight))
    def test_rounding_counter_excludes_no_update(self):
        m=Fake();configure(m,'bf16')
        with torch.no_grad():
            for p in embeddings(m).values():p.fill_(1.)
        record={n:dict(before=p.clone(),shadow=torch.tensor([[1.00001,1.],[1.,1.]]),active_gradient=1) for n,p in embeddings(m).items()}
        for r in after_audit(m,record).values():
            self.assertEqual(r['fp32_shadow_changed'],1);self.assertEqual(r['actual_changed'],0)
            self.assertEqual(r['unchanged_despite_fp32_change'],1);self.assertEqual(r['erased_by_storage_cast_alone'],1)
    def test_fp32_changes_survive(self):
        m=Fake();configure(m,'fp32');record={}
        with torch.no_grad():
            for n,p in embeddings(m).items():
                p.fill_(1.);before=p.clone();p.add_(.00001);record[n]=dict(before=before,shadow=p.clone(),active_gradient=4)
        for r in after_audit(m,record).values():self.assertEqual(r['actual_changed'],4);self.assertEqual(r['unchanged_despite_fp32_change'],0)

if __name__=='__main__':unittest.main()
