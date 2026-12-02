import copy
import unittest
import curated_tracking as ct

class CuratedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.pack=ct.build()

    def test_split_and_replay(self):
        audit=ct.audit(self.pack)
        self.assertEqual(audit['train']['stories'],672)
        self.assertEqual(audit['dev']['stories'],240)
        self.assertEqual(audit['dev_extraction']['wording']['training_seen'],0)
        self.assertEqual(audit['dev_extraction']['both']['training_seen'],0)
        self.assertEqual({r['order'] for r in self.pack['train']},{0,1,2})
        self.assertEqual({r['order'] for r in self.pack['dev'] if r['category']=='both'},{3,4,5})

    def test_metadata_never_enters_prompts(self):
        r=copy.deepcopy(self.pack['train'][0]);p=ct.direct_prompt(r);e=ct.event_prompt(r,r['story'].splitlines()[0])
        r.update(answer='POISON',events=[],states=[],canonical=[],category='POISON')
        self.assertEqual(ct.direct_prompt(r),p)
        self.assertEqual(ct.event_prompt(r,r['story'].splitlines()[0]),e)

    def test_strict_extraction(self):
        names=['Leo','Maya','key']
        self.assertEqual(ct.canonical_prediction('move Leo hall',names,ct.ROOMS),'Leo moves to the hall.')
        for text in ('move key hall','pick_up Leo book','drop Leo key','move Zuri hall','move Leo hall extra'):
            with self.assertRaises(ValueError):ct.canonical_prediction(text,names,ct.ROOMS)

    def test_failed_extraction_has_no_gold_fallback(self):
        from entity_tracker import EntityTracker
        rows=self.pack['dev'][:2]
        extracted={t['id']:'invalid' for t in ct.extraction_items(rows)}
        answers,histories,failures=ct.hybrid_rollout(EntityTracker(),rows,extracted)
        self.assertEqual(list(answers.values()),['<invalid>']*2)
        self.assertTrue(all(not h for h in histories.values()))
        self.assertEqual(len(failures),2)

    def test_inference_does_not_read_gold_events(self):
        from entity_tracker import EntityTracker
        rows=copy.deepcopy(self.pack['dev'][:2]);items=ct.extraction_items(rows)
        extracted={t['id']:t['target'] for t in items};model=EntityTracker()
        first=ct.hybrid_rollout(model,rows,extracted)
        for row in rows:row.update(events=None,states=None,answer='POISON')
        self.assertEqual(ct.hybrid_rollout(model,rows,extracted),first)

    def test_pair_scoring_requires_both(self):
        rows=self.pack['dev'][:2];answers={r['id']:r['answer'] for r in rows}
        answers[rows[0]['id']]='wrong';s=ct.score(rows,answers)['overall']
        self.assertEqual(s['accuracy'],.5);self.assertEqual(s['pair_accuracy'],0)

if __name__=='__main__':unittest.main()
