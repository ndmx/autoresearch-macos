import copy
import unittest
import torch
import curated_tracking as ct
import structured_extraction as se
from prepare import Tokenizer
from scripts.run_curated_tracking import TOKENIZER


class StructuredTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tokenizer=Tokenizer.from_directory(TOKENIZER)
        cls.row=ct.build()['train'][0]

    def test_observations_ignore_gold(self):
        row=copy.deepcopy(self.row)
        expected=se.observations([row],self.tokenizer)
        for key in ('events','states','answer','canonical','trajectory'):
            row[key]='poison'
        self.assertEqual(expected,se.observations([row],self.tokenizer))

    def test_mentions_follow_surface_order_and_token_boundaries(self):
        row=dict(self.row,story='The book was taken by Maya.',names=['Maya','Leo','book'])
        item=se.observations([row],self.tokenizer)[0]
        self.assertEqual(item['candidates'],['book','Maya'])
        for pos,name in zip(item['positions'],item['candidates']):
            self.assertTrue(self.tokenizer.decode(item['prompt'][1:pos+1]).rstrip('.,').endswith(name))
        row['story']='Maya takes the book.'
        self.assertEqual(se.observations([row],self.tokenizer)[0]['candidates'],['Maya','book'])

    def test_training_labels_reconstruct_gold(self):
        items=se.training_items([self.row],self.tokenizer)
        gold=ct.extraction_items([self.row])
        for item,expected in zip(items,gold):
            a,s,t=item['label']
            self.assertEqual(' '.join((se.ACTIONS[a],item['candidates'][s],item['candidates'][t])),expected['target'])

    def test_pointers_only_mask_padding_and_backpropagate(self):
        torch.manual_seed(7)
        model=se.StructuredExtractor(dict(sequence_len=32,vocab_size=64,n_layer=2,n_head=2,n_kv_head=2,n_embd=16,window_pattern='L'))
        items=[dict(prompt=[1,2,3,4],positions=[1,2]),dict(prompt=[1,3,4],positions=[1])]
        outputs=model(*se.batch(items,0,'cpu'))
        self.assertTrue(torch.isfinite(outputs[1][0]).all())
        self.assertEqual(outputs[1][1,1].item(),-1e9)
        loss=se.loss(outputs,torch.tensor([[0,1,0],[2,0,0]]));loss.backward()
        for head in (model.action,model.subject_query,model.target_query):
            self.assertGreater(head.weight.grad.abs().sum().item(),0)
        # An event before right padding sees identical causal context.
        model.eval()
        with torch.no_grad():
            alone=model(*se.batch(items[1:],0,'cpu'))
            for together,single in zip(outputs,alone):
                self.assertTrue(torch.allclose(together[1,:single.shape[1]],single[0],atol=1e-6))

    def test_scores_do_not_credit_valid_wrong_fields(self):
        gold=ct.extraction_items([self.row]);p={x['id']:x['target'] for x in gold}
        first=gold[0];parts=p[first['id']].split();parts[0]='nonsense';p[first['id']]=' '.join(parts)
        score=se.field_scores([self.row],p)['overall']
        self.assertEqual(score['arguments'],len(gold))
        self.assertEqual(score['action'],len(gold)-1)

if __name__=='__main__':unittest.main()
