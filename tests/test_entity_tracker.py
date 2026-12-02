import unittest
from unittest.mock import patch
import torch
from torch.nn import functional as F
from entity_tracker import EntityTracker,parse_event,update_features,readout_features,training_tensors,rollout,values
from tracking_transition import transitions,evaluate_rollout
from scripts.train_entity_tracker import feature_audit
from scripts.build_carrier_orders import build
from scripts.build_mini_world import PEOPLE,ROOMS,OBJECTS


class EntityTrackerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows=build();cls.rows=[r for r in rows if r['split']=='train'][:2]
        cls.v={'people':PEOPLE,'rooms':ROOMS,'objects':OBJECTS}

    def test_text_parser_rejects_unsupported_and_unknown_entities(self):
        names=['Maya','Leo','key']
        self.assertEqual(parse_event('Maya picks up the key.',names,ROOMS),('pick_up','Maya','key'))
        for text in ['Maya drops the key.','Sam moves to the hall.','The key is in the moon.']:
            with self.assertRaises(ValueError):parse_event(text,names,ROOMS)

    def test_names_are_references_not_features(self):
        a=update_features(['Maya','Leo','key'],ROOMS,['kitchen','hall','Maya'],'Leo moves to the garden.')
        b=update_features(['Zed','Ada','coin'],ROOMS,['kitchen','hall','Zed'],'Ada moves to the garden.')
        torch.testing.assert_close(a,b,rtol=0,atol=0)
        self.assertEqual(a.shape,(3,6,13))
        self.assertTrue(set(a.flatten().tolist())<={0.,1.})

    def test_person_and_room_permutations_are_equivariant(self):
        torch.manual_seed(9);m=EntityTracker();n=['Maya','Leo','key'];s=['kitchen','hall','Maya'];event='Leo moves to the garden.'
        x=update_features(n,ROOMS,s,event);rx=readout_features(n,ROOMS,s)
        n2=['Leo','Maya','key'];s2=['hall','kitchen','Maya']
        y=update_features(n2,ROOMS,s2,event)
        expected=m.update_logits(x)[[1,0,2]][:,[0,1,2,3,5,4]]
        torch.testing.assert_close(m.update_logits(y),expected)
        torch.testing.assert_close(m.answer_logits(readout_features(n2,ROOMS,s2)),m.answer_logits(rx))
        r2=list(reversed(ROOMS));perm=[0]+[list(ROOMS).index(r)+1 for r in r2]
        torch.testing.assert_close(m.update_logits(update_features(n,r2,s,event)),m.update_logits(x)[:,perm+[4,5]])
        torch.testing.assert_close(m.answer_logits(readout_features(n,r2,s)),m.answer_logits(rx)[perm])

    def test_zero_weights_do_not_solve_world(self):
        m=EntityTracker()
        with torch.no_grad():
            for p in m.parameters():p.zero_()
        pred=rollout(m,self.rows,ROOMS);result=evaluate_rollout(self.rows,pred,self.v)
        self.assertEqual(result['final_answer']['overall']['correct'],0)
        for h in pred.values():
            self.assertEqual(len(h),5)
            self.assertTrue(all(t['generated']=='unknown unknown unknown\nAnswer: unknown' for t in h))

    def test_inference_uses_own_state_and_no_gold_metadata(self):
        torch.manual_seed(8);m=EntityTracker();normal=rollout(m,self.rows,ROOMS)
        poisoned=[dict(r,events='SECRET',answer='SECRET',carrier='SECRET',query_object='SECRET') for r in self.rows]
        with patch('entity_tracker.transitions',side_effect=AssertionError('gold read')):
            self.assertEqual(rollout(m,poisoned,ROOMS),normal)
        # Scorer verifies every input equals the previous generated state.
        evaluate_rollout(self.rows,normal,self.v)

    def test_both_neural_heads_receive_training_gradients(self):
        items=[t for r in self.rows for t in transitions(r,self.v)]
        x,y,rx,answer=training_tensors(items,ROOMS);m=EntityTracker()
        loss=F.cross_entropy(m.update_logits(x).flatten(0,1),y.flatten())+F.cross_entropy(m.answer_logits(rx),answer)
        loss.backward()
        for head in [m.update_net,m.readout_net]:
            self.assertTrue(any(p.grad is not None and p.grad.abs().sum()>0 for p in head.parameters()))
        self.assertEqual(y[4].tolist(),[values(items[4]['columns'],ROOMS).index(v) for v in items[4]['state']])
        self.assertEqual(sum(p.numel() for p in m.parameters()),562)

    def test_feature_audit_discloses_shared_local_inputs(self):
        items=[t for r in self.rows for t in transitions(r,self.v)]
        result=feature_audit(items,items,ROOMS)['dev']['overall']
        self.assertEqual(result['seen_entity_inputs'],len(items)*3)
        self.assertEqual(result['seen_feature_inputs'],len(items))
