import copy
import unittest
from short_continuations import apply,build,check,make,render,KINDS,batches,encode

class ShortTests(unittest.TestCase):
    def test_mixture_preserves_broad_rows_and_masks_prompt(self):
        import numpy as np
        from pathlib import Path
        from unittest.mock import patch
        class Tok:
            def get_bos_token_id(self):return 0
            def encode(self,text,prepend=None):return ([prepend] if prepend is not None else [])+[ord(c) for c in text]
        tok=Tok();row=make('deliver',('Maya','Leo','Nora'),'key',('kitchen','garden','hall'))
        enc=encode(row,tok);boundary=len(tok.encode(row['prompt'],prepend=0))
        self.assertFalse((enc[:boundary]>>16).any());self.assertTrue((enc[boundary:]>>16).all());self.assertEqual(enc[-1]&65535,0)
        with patch('document_data.load_pools',return_value=({'stories':[np.arange(1,6000)]},{'stories':1})):
            c=batches(Path('.'),[row],tok,42,'control');t=batches(Path('.'),[row],tok,42,'targeted')
            for _ in range(3):
                cx,cy,cm=next(c);tx,ty,tm=next(t)
                self.assertTrue(np.array_equal(cx[:2],tx[:2]));self.assertTrue(np.array_equal(cy[:2],ty[:2]));self.assertTrue(tm[:2].all());self.assertFalse(tm[2:].all())
    def test_remote_handoff_and_wrong_holder_rejected(self):
        s={'people':{'Maya':'hall','Leo':'garden'},'objects':{'key':('person','Maya')}}
        with self.assertRaises(AssertionError):apply(s,('give','Maya','key','Leo'))
        with self.assertRaises(AssertionError):apply(s,('drop','Leo','key'))
        with self.assertRaises(AssertionError):apply(s,('pickup','Leo','key'))
    def test_drop_stays_behind(self):
        s={'people':{'Maya':'hall'},'objects':{'key':('person','Maya')}}
        s=apply(s,('drop','Maya','key'));s=apply(s,('move','Maya','garden'))
        self.assertEqual(s['objects']['key'],('room','hall'))
    def test_all_families_complete_goal_and_preserve_other(self):
        for kind in KINDS:
            r=make(kind,('Maya','Leo','Nora'),'key',('kitchen','garden','hall'))
            self.assertEqual(check(r)['objects']['key'],('person','Leo'))
            self.assertEqual(r['completion'],' '+' '.join(map(render,r['target_events'])))
            bad=copy.deepcopy(r);bad['target_events']=[]
            with self.assertRaises(AssertionError):check(bad)
    def test_split_whole_triples_and_deterministic(self):
        pack=build();self.assertEqual(pack,build());self.assertEqual(len(pack['train']),3072)
        train={tuple(sorted(r['people'])) for r in pack['train']}
        for split in ('combinations','arrangements'):
            self.assertEqual(len(pack[split]),96)
            self.assertFalse(train&{tuple(sorted(r['people'])) for r in pack[split]})
            for r in pack[split]:check(r)

if __name__=='__main__':unittest.main()
