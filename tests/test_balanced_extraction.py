import unittest
import balanced_extraction as b
import extraction_language as lang
import structured_extraction as se
from prepare import Tokenizer
from scripts.run_curated_tracking import TOKENIZER

class BalancedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack=lang.build();cls.cases=b.balanced_cases(cls.pack['train'])
    def test_complete_balanced_coverage(self):
        self.assertEqual(b.audit(self.pack['train'],self.cases)['unique_prompts'],1584)
        self.assertEqual(self.cases,b.balanced_cases(self.pack['train']))
    def test_same_occurrence_ids_actions_and_templates(self):
        t=Tokenizer.from_directory(TOKENIZER)
        old=se.training_items(self.pack['train'],t);new=b.encode_cases(self.cases,t)
        self.assertEqual([i['id'] for i in old],[i['id'] for i in new])
        self.assertEqual([i['label'][0] for i in old],[i['label'][0] for i in new])
        expected=[ti for r in self.pack['train'] for ti in r['template_ids']]
        self.assertEqual(expected,[c['template'] for c in self.cases])
        for i,c in zip(new,self.cases):
            a,s,t=i['label'];self.assertEqual(' '.join((se.ACTIONS[a],i['candidates'][s],i['candidates'][t])),c['expected'])
    def test_fresh_preserves_semantics_and_heldout_forms(self):
        fresh=b.fresh_rows(self.pack['dev']);original=[r for r in self.pack['dev'] if not r['category'].startswith('old_')]
        self.assertEqual(len(fresh),240)
        for r,o in zip(fresh,original):
            self.assertEqual(r['events'],o['events']);self.assertEqual(r['states'],o['states'])
        trained={f for ts in lang.TRAIN.values() for f in ts}
        self.assertFalse(trained & {f for ts in b.FRESH.values() for f in ts})

if __name__=='__main__':unittest.main()
