import copy
import unittest
from types import SimpleNamespace
from tracking_trace import columns,truth,prompt_text,target_text,parse,evaluate,encode_example,readout
from scripts.build_carrier_orders import build
from scripts.build_mini_world import PEOPLE,ROOMS,OBJECTS
from scripts.build_tracking_trace_pack import build_rows


class Tokenizer:
    enc=SimpleNamespace(encode_single_token=lambda _:2)
    def get_bos_token_id(self):return 0
    def encode(self,text,prepend=None):
        tokens=[ord(c)+3 for c in text]
        return tokens if prepend is None else [prepend]+tokens


class TraceTests(unittest.TestCase):
    def setUp(self):
        self.rows=[r for r in build() if r['split']=='train'][:2]
        self.v={'people':PEOPLE,'rooms':ROOMS,'objects':OBJECTS}

    def test_updates_only_mover_and_keeps_ownership_distinct_from_room(self):
        for row in self.rows:
            expected=truth(row,self.v);names=expected['columns'];states=expected['states']
            self.assertEqual(states[0][2],'unknown')
            self.assertEqual(states[1][2],row['events'][1]['target'])
            self.assertEqual(states[3][2],row['carrier'])
            self.assertEqual(states[4][2],row['carrier'])
            mover=row['events'][4]['subject'];other=next(n for n in names[:2] if n!=mover)
            self.assertEqual(states[4][names.index(other)],states[3][names.index(other)])
            self.assertEqual(readout(states[-1],names,ROOMS),row['answer'])

    def test_prompt_depends_only_on_visible_story_and_question(self):
        row=self.rows[0];changed=dict(row,carrier='SECRET',other='SECRET',events='SECRET',answer='SECRET',query_object='SECRET')
        self.assertEqual(prompt_text(changed),prompt_text(row))
        self.assertNotIn('SECRET',prompt_text(row))
        self.assertEqual(columns(row)[:2],sorted([row['carrier'],row['other']]))

    def test_mask_shift_stop_and_no_truncation(self):
        row=self.rows[0];t=Tokenizer();e=encode_example(row,t,2048,400,self.v);n=len(e['prompt'])
        self.assertEqual(e['y'][:n-1],[-1]*(n-1))
        self.assertEqual(e['y'][n-1:],t.encode(' '+target_text(truth(row,self.v)))+[2])
        self.assertEqual(e['x'][n:],t.encode(' '+target_text(truth(row,self.v))))
        for context,budget in [(10,400),(2048,2)]:
            with self.assertRaises(ValueError):encode_example(row,t,context,budget,self.v)

    def test_correct_answer_does_not_hide_wrong_earlier_state(self):
        pred={r['id']:target_text(truth(r,self.v)) for r in self.rows}
        state=truth(self.rows[0],self.v);state['states'][1][0]='unknown';pred[self.rows[0]['id']]=target_text(state)
        result=evaluate(self.rows,pred,self.v)
        self.assertEqual(result['pairs']['overall']['pair_accuracy'],1)
        self.assertEqual(result['state']['overall']['trace_correct'],1)
        self.assertEqual(result['state']['overall']['step_correct'],[2,1,2,2,2])
        self.assertEqual(result['state']['overall']['first_error_step']['2'],1)

    def test_strict_parser_and_final_state_disagreement(self):
        text=target_text(truth(self.rows[0],self.v));self.assertIsNotNone(parse(text))
        for malformed in (text+'\nAnswer: hall',text.replace('2 ','1 ',1),text.replace('\n3 ','\n',1)):
            self.assertIsNone(parse(malformed))
        pred={r['id']:target_text(truth(r,self.v)) for r in self.rows}
        state=truth(self.rows[0],self.v);state['answer']='unknown';pred[self.rows[0]['id']]=target_text(state)
        result=evaluate(self.rows,pred,self.v)
        self.assertEqual(result['state']['overall']['trace_correct'],2)
        self.assertEqual(result['state']['overall']['readout_consistent'],1)
        self.assertEqual(result['state']['overall']['all_fields_correct'],1)

    def test_export_rejects_eval_wrong_labels_duplicates_and_reproduces(self):
        self.assertEqual(build_rows(self.rows,self.v),build_rows(self.rows,self.v))
        for rows in ([dict(self.rows[0],split='dev')],[dict(self.rows[0],answer='unknown')],self.rows+self.rows):
            with self.assertRaises(ValueError):build_rows(rows,self.v)
        with self.assertRaises(ValueError):evaluate(self.rows,{},self.v)

    def test_chunk_cleanup_wrapper_preserves_greedy_batch_outputs(self):
        import torch
        from mini_world_data import generate_answers
        from scripts.train_tracking_trace import predict
        class Token:
            enc=SimpleNamespace(encode_single_token=lambda _:2)
            def get_bos_token_id(self):return 0
            def decode(self,tokens):return ''.join(chr(t-3) for t in tokens)
        class Model:
            config=SimpleNamespace(sequence_len=16)
            def eval(self):pass
            def __call__(self,x):
                logits=torch.full((*x.shape,128),-10.)
                for b in range(x.shape[0]):
                    for t in range(x.shape[1]):
                        token=ord('h')+3 if int(x[b,t])==5 else 2
                        logits[b,t,token]=10
                return logits
        examples=[{'id':str(i),'prompt':[0]*(1+i%3)+[5]} for i in range(37)]
        reference=generate_answers(Model(),examples,Token(),'cpu',4)
        self.assertEqual(predict(Model(),examples,Token(),4,[],'test',device='cpu',chunk_size=16),reference)
