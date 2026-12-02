import unittest
import numpy as np
import torch
from answer_focus import encode_record, decode_batch, objective
from document_data import packed_batches

class AnswerFocusTests(unittest.TestCase):
    def test_packing_preserves_tokens_and_terminal_domain(self):
        # QA [BOS, prompt, answer], then a story. Stop BOS belongs to QA.
        qa=encode_record([0,11,12],'arithmetic',2)
        story=encode_record([0,21,22],'stories')
        def records():
            while True: yield 'arithmetic',qa; yield 'stories',story
        batches=packed_batches(records(),1,4)
        x,y,g,m=decode_batch(*next(batches),0)
        self.assertEqual(x.tolist(),[[0,11,12,0]])
        self.assertEqual(y.tolist(),[[11,12,0,21]])
        self.assertEqual(g.tolist(),[[1,1,1,0]])
        self.assertEqual(m.tolist(),[[False,True,True,True]])
        x2,y2,_,_=decode_batch(*next(batches),0)
        self.assertEqual(x2[0,0],y[0,-1])
    def test_prompt_gradient_zero_and_domain_weights_preserved(self):
        loss=torch.tensor([2.,100.,3.,4.,200.,5.,6.],requires_grad=True)
        groups=torch.tensor([0,1,1,1,2,2,2]);selected=torch.tensor([1,0,1,1,0,1,1],dtype=torch.bool)
        value=objective(loss,groups,selected,'focus');value.backward()
        self.assertAlmostEqual(value.item(),.6*2+.2*3.5+.2*5.5,places=6)
        torch.testing.assert_close(loss.grad,torch.tensor([.6,0,.1,.1,0,.1,.1]))
    def test_full_loss_includes_prompts(self):
        loss=torch.tensor([2.,6.],requires_grad=True)
        value=objective(loss,torch.tensor([0,1]),torch.tensor([True,False]),'full')
        value.backward();torch.testing.assert_close(loss.grad,torch.tensor([.5,.5]))
    def test_no_silent_missing_domain(self):
        with self.assertRaises(ValueError):objective(torch.ones(2),torch.zeros(2,dtype=torch.long),torch.ones(2,dtype=torch.bool),'focus')
    def test_answer_boundary_required(self):
        with self.assertRaises(ValueError):encode_record([0,1,2],'tracking')
