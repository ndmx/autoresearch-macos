import unittest
from types import SimpleNamespace
from scripts.build_carrier_orders import build
from scripts.build_mini_world import PEOPLE, ROOMS, OBJECTS
from tracking_state import encode_example, evaluate, parse, prompt_text, target_text, truth


class Tokenizer:
    enc=SimpleNamespace(encode_single_token=lambda _:2)
    def get_bos_token_id(self):return 0
    def encode(self,text,prepend=None):
        tokens=[ord(c)+3 for c in text]
        return tokens if prepend is None else [prepend]+tokens


class StateTests(unittest.TestCase):
    def setUp(self):
        self.rows=[r for r in build() if r['split']=='train'][:2]
        self.v={'people':PEOPLE,'rooms':ROOMS,'objects':OBJECTS}

    def test_prompt_excludes_all_target_and_metadata_fields(self):
        r=self.rows[0]
        altered=dict(r,answer='SECRET',carrier='SECRET',other='SECRET',events='SECRET',id='SECRET')
        self.assertEqual(prompt_text(r),prompt_text(altered))
        self.assertNotIn('SECRET',prompt_text(altered))

    def test_target_mask_shift_and_budget(self):
        r=self.rows[0];t=Tokenizer();e=encode_example(r,t,1024,100,self.v);n=len(e['prompt'])
        self.assertEqual(e['y'][:n-1],[-1]*(n-1))
        self.assertEqual(e['y'][n-1:],t.encode(' '+target_text(truth(r,self.v)))+[2])
        self.assertEqual(e['x'][n:],t.encode(' '+target_text(truth(r,self.v))))
        for context,budget in [(10,100),(1024,2)]:
            with self.assertRaises(ValueError):encode_example(r,t,context,budget,self.v)

    def test_final_answer_does_not_hide_wrong_state_or_malformed_output(self):
        predictions={r['id']:target_text(truth(r,self.v)) for r in self.rows}
        r=self.rows[0];predictions[r['id']]=predictions[r['id']].replace('Holder: '+r['carrier'],'Holder: Nobody')
        result=evaluate(self.rows,predictions,self.v)
        self.assertEqual(result['pairs']['overall']['pair_accuracy'],1)
        self.assertEqual(result['state']['overall']['all_fields_correct'],1)
        predictions[r['id']]+='\nAnswer: garden'
        result=evaluate(self.rows,predictions,self.v)
        self.assertEqual(result['state']['overall']['format_valid'],1)
        self.assertEqual(result['final_answer']['overall']['correct'],1)
        self.assertIsNone(parse('kitchen'))

    def test_requires_exact_ids_and_valid_truth(self):
        with self.assertRaises(ValueError):evaluate(self.rows,{},self.v)
        with self.assertRaises(ValueError):truth(dict(self.rows[0],answer='unknown'),self.v)
