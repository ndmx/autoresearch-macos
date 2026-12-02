import unittest
import torch
import drop_tracker as d
import entity_tracker as base
import entity_stress as stress

class DropTests(unittest.TestCase):
    def test_warm_start_preserves_logits(self):
        torch.manual_seed(4);old=base.EntityTracker();new=d.DropTracker();new.initialize_from(old.state_dict())
        for r in d.local_table():
            if r['action']=='drop':continue
            a=old.update_logits(base.update_features(r['names'],r['rooms'],r['previous'],r['event']))
            b=new.update_logits(d.features(r['names'],r['rooms'],r['previous'],r['event']))
            self.assertTrue(torch.equal(a,b))
    def test_drop_removes_holder_and_preserves_room(self):
        rows=[r for r in d.local_table() if r['action']=='drop'];self.assertEqual(len(rows),24)
        for r in rows:
            holder=r['previous'][2];location=r['previous'][r['names'].index(holder)]
            self.assertEqual(r['state'],r['previous'][:2]+[location]);self.assertEqual(r['answer'],location)
    def test_story_labels_and_pairs(self):
        rows=d.build_stories();self.assertEqual(len(rows),432);self.assertEqual(rows,d.build_stories())
        fake={r['id']:[dict(previous=['unknown']*3 if i==0 else r['states'][i-1],event=t,state=r['states'][i],answer=r['answers'][i]) for i,t in enumerate(r['story'].splitlines())] for r in rows}
        self.assertEqual(stress.score(rows,fake)['pairs'],dict(count=216,both_correct=216))
    def test_no_gold_in_rollout(self):
        rows=d.build_stories()[:2];model=d.DropTracker();expected=d.rollout(model,rows)
        poisoned=[dict(r,states='poison',answers='poison',events='poison') for r in rows]
        self.assertEqual(expected,d.rollout(model,poisoned))
    def test_unsupported_text_rejected(self):
        with self.assertRaises(ValueError):d.parse_event('Maya releases the key.',list(d.PEOPLE)+[d.OBJ],list(d.ROOMS))
        with self.assertRaises(ValueError):d.parse_event('Nobody drops the key.',list(d.PEOPLE)+[d.OBJ],list(d.ROOMS))

if __name__=='__main__':unittest.main()
