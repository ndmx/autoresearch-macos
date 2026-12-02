import copy,unittest
from unittest.mock import patch
import torch
from entity_stress import build,materialize,rollout,score
from entity_tracker import EntityTracker
from lessons.mini_world import Event
from scripts.evaluate_entity_stress import rename_check


class EntityStressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=build(pairs_per_cell=1,lengths=(10,25))

    def perfect(self):
        result={}
        for r in self.rows:
            previous=['unknown']*3;history=[]
            for event,state,answer in zip(r['story'].splitlines(),r['states'],r['answers']):
                history.append({'previous':previous,'event':event,'state':state,'answer':answer});previous=state
            result[r['id']]=history
        return result

    def test_builder_is_deterministic_legal_and_balanced(self):
        self.assertEqual(self.rows,build(pairs_per_cell=1,lengths=(10,25)))
        self.assertEqual(len(self.rows),24)
        for r in self.rows:
            self.assertEqual(len(r['events']),r['length'])
            replay=materialize([Event(**e) for e in r['events']],r['names'][:2],r['rooms'],r['names'][2])
            self.assertEqual(replay['states'],r['states']);self.assertEqual(replay['answers'],r['answers'])
        self.assertEqual(score(self.rows,self.perfect())['pairs'],{'count':12,'both_correct':12})

    def test_perfect_renamed_histories_match_and_wrong_state_fails(self):
        pred=self.perfect();self.assertTrue(rename_check(self.rows,pred)['passed'])
        r=self.rows[0];k=r['id'];pred[k][2]['answer']='unknown' if r['answers'][2]!='unknown' else r['rooms'][0]
        s=score(self.rows,pred)
        self.assertEqual(s['groups']['overall']['all_states_and_answers_correct'],len(self.rows)-1)
        self.assertEqual(s['errors'][0]['first_error_step'],3)
        self.assertFalse(rename_check(self.rows,pred)['passed'])

    def test_variable_length_inference_ignores_gold_and_keeps_weights(self):
        torch.manual_seed(3);model=EntityTracker();before={k:v.clone() for k,v in model.state_dict().items()}
        rows=[dict(r,states='SECRET',answers='SECRET',events='SECRET') for r in self.rows]
        with patch('entity_stress.materialize',side_effect=AssertionError('gold access')):
            pred=rollout(model,rows)
        score(self.rows,pred)
        for r in self.rows:self.assertEqual(len(pred[r['id']]),r['length'])
        self.assertTrue(all(torch.equal(before[k],v) for k,v in model.state_dict().items()))

    def test_scorer_rejects_gold_repair_and_missing_history(self):
        p=self.perfect();k=self.rows[0]['id'];p[k][2]['previous']=['broken']*3
        with self.assertRaises(ValueError):score(self.rows,p)
        p=self.perfect();p[k].pop()
        with self.assertRaises(ValueError):score(self.rows,p)
