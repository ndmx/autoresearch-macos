import importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('score',Path(__file__).resolve().parents[1]/'scripts/report_smollm2_lora.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class ScoringTests(unittest.TestCase):
    def row(self,text,answer='hall',choices=None):return dict(completion=text,answer=answer,choices=choices or ['hall','garden','kitchen'])
    def test_sentence_separates_format_from_fact(self):
        s=m.score(self.row('It is in the hall.'));self.assertTrue(s['semantic']);self.assertFalse(s['format_valid'])
    def test_two_candidates_ambiguous(self):self.assertFalse(m.score(self.row('garden or hall'))['semantic'])
    def test_negation_is_not_correct(self):self.assertFalse(m.score(self.row('It is not in the hall.'))['semantic'])
    def test_nobody_synonym(self):self.assertTrue(m.score(self.row('No one is carrying it.', 'nobody',['Maya','Leo','nobody']))['semantic'])
    def test_word_boundaries(self):self.assertFalse(m.score(self.row('hallway'))['semantic'])
    def test_normalization(self):self.assertTrue(m.score(self.row('  HALL.  '))['exact'])
if __name__=='__main__':unittest.main()
