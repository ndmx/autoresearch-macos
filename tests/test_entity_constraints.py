import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from entity_constraints import FinalEventConstraint,candidates
class Tok:
    eos_token_id=2000
    def encode(self,s,**kw):return [1000] if s=='</think>' else list(map(ord,s))
class ConstraintTests(unittest.TestCase):
    es=dict(people=['A','B'],rooms=['front den','rear den'],objects=['key','blue key'])
    def test_reasoning_unrestricted(self):
        c=FinalEventConstraint(Tok(),self.es);self.assertIsNone(c.allowed([99]));self.assertIsNone(c.allowed([99,77,88]))
    def test_all_role_valid_candidates_remain(self):
        self.assertEqual(len(candidates(self.es)),16)
        for event in candidates(self.es):
            c=FinalEventConstraint(Tok(),self.es);c.allowed([99]);prefix=[99,7,1000]
            for token in Tok().encode('\n\n'+json.dumps(event))+[2000]:
                self.assertIn(token,c.allowed(prefix));prefix.append(token)
    def test_truncation_not_allowed(self):
        c=FinalEventConstraint(Tok(),self.es);c.allowed([99]);prefix=[99,1000]+Tok().encode('\n\n{"action": "move", "subject": "A", "target": "')
        self.assertNotIn(ord('d'),c.allowed(prefix));self.assertNotIn(2000,c.allowed(prefix))
    def test_eos_prefetch(self):
        c=FinalEventConstraint(Tok(),self.es);c.allowed([99]);event=candidates(self.es)[0]
        tokens=[99,1000]+Tok().encode('\n\n'+json.dumps(event))+[2000]
        self.assertEqual(c.allowed(tokens),[2000])
    def test_no_sentence_input(self):
        self.assertIn(dict(action='move',subject='B',target='rear den'),candidates(self.es))
if __name__=='__main__':unittest.main()
