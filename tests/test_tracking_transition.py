import copy
import unittest
from unittest.mock import patch
from tracking_transition import (transitions,build_rows,audit,rollout,evaluate_rollout,
                                 evaluate_single,encode_example,target_text,parse)
from scripts.build_carrier_orders import build
from scripts.build_mini_world import PEOPLE,ROOMS,OBJECTS
from test_tracking_trace import Tokenizer


class TransitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        all_rows=build()
        cls.train=[r for r in all_rows if r['split']=='train']
        cls.dev=[r for r in all_rows if r['split']=='dev']
        cls.v={'people':PEOPLE,'rooms':ROOMS,'objects':OBJECTS}

    def perfect(self,rows):
        lookup={t['prompt']:target_text(t['state'],t['answer']) for r in rows for t in transitions(r,self.v)}
        return rollout(rows,self.v,lambda items:{e['id']:lookup[e['prompt_text']] for e in items})

    def test_training_export_and_overlap_are_honest(self):
        rows=build_rows(self.train,self.v);report=audit(self.train,self.dev,self.v)
        self.assertEqual(len(rows),3360)
        self.assertEqual(report['whole_story_overlap'],0)
        self.assertEqual(report['unique_training_transitions'],870)
        self.assertEqual(report['dev']['overall']['seen_transition_instances'],1152)
        self.assertEqual(report['dev']['heldout_both']['seen_transition_instances'],0)
        for bad in ([self.dev[0]],self.train[:1]*2):
            with self.assertRaises(ValueError):build_rows(bad,self.v)
        with self.assertRaises(ValueError):audit(self.train,self.train[:1],self.v)

    def test_targets_preserve_other_person_and_holder(self):
        row=self.train[0];ts=transitions(row,self.v)
        self.assertEqual(ts[0]['previous'],['unknown']*3)
        for i in range(1,5):self.assertEqual(ts[i]['previous'],ts[i-1]['state'])
        mover=row['events'][-1]['subject'];names=ts[-1]['columns']
        other=next(n for n in names[:2] if n!=mover)
        self.assertEqual(ts[-1]['state'][names.index(other)],ts[-1]['previous'][names.index(other)])
        self.assertEqual(ts[-1]['state'][2],row['carrier'])
        self.assertEqual(ts[-1]['answer'],row['answer'])

    def test_mask_stop_and_bounds(self):
        item=transitions(self.train[0],self.v)[0];tok=Tokenizer()
        e=encode_example(item,tok,2048,200);n=len(e['prompt'])
        self.assertEqual(e['y'][:n-1],[-1]*(n-1))
        self.assertEqual(e['y'][n-1:],tok.encode(' '+target_text(item['state'],item['answer']))+[2])
        for context,limit in [(10,200),(2048,1)]:
            with self.assertRaises(ValueError):encode_example(item,tok,context,limit)

    def test_perfect_chain_and_single_scoring(self):
        rows=self.dev[:4];pred=self.perfect(rows);r=evaluate_rollout(rows,pred,self.v)
        self.assertEqual(r['state']['overall']['all_updates_and_answers_correct'],4)
        self.assertEqual(r['pairs']['overall']['pair_accuracy'],1)
        items=[t for row in rows for t in transitions(row,self.v)]
        single=evaluate_single(items,{t['id']:target_text(t['state'],t['answer']) for t in items},self.v,set())
        self.assertEqual(single['unseen_input']['both_correct'],20)

    def test_rollout_reads_no_gold_and_reuses_wrong_predicted_state(self):
        row=dict(self.train[0],events='SECRET',answer='SECRET',carrier='SECRET',query_object='SECRET')
        prompts=[]
        def generate(items):
            prompts.extend(e['prompt_text'] for e in items)
            return {e['id']:'hall garden unknown\nAnswer: unknown' for e in items}
        with patch('tracking_transition.truth',side_effect=AssertionError('gold accessed')):
            result=rollout([row],self.v,generate)
        self.assertEqual(len(prompts),5)
        self.assertIn('State: unknown unknown unknown',prompts[0])
        self.assertIn('State: hall garden unknown',prompts[1])
        self.assertNotIn('SECRET',''.join(prompts))
        self.assertNotIn(row['story'].splitlines()[-1],prompts[0])
        self.assertEqual(result[row['id']][1]['previous'],['hall','garden','unknown'])

    def test_malformed_stops_without_gold_repair(self):
        calls=[];rows=self.train[:2]
        def generate(items):
            calls.append(items);return {e['id']:'nonsense' for e in items}
        pred=rollout(rows,self.v,generate)
        self.assertEqual(len(calls),1)
        score=evaluate_rollout(rows,pred,self.v)
        self.assertEqual(score['state']['overall']['completed'],0)
        self.assertEqual(score['final_answer']['overall']['correct'],0)
        self.assertEqual(score['state']['overall']['first_error_step']['1'],2)

    def test_answer_not_overridden_and_history_corruption_rejected(self):
        rows=self.train[:2];pred=self.perfect(rows);k=rows[0]['id']
        pred[k][-1]['generated']=pred[k][-1]['generated'].split('\n')[0]+'\nAnswer: unknown'
        r=evaluate_rollout(rows,pred,self.v)
        self.assertEqual(r['state']['overall']['all_states_correct'],2)
        self.assertEqual(r['final_answer']['overall']['correct'],1)
        pred[k][1]['previous']=['unknown']*3
        with self.assertRaises(ValueError):evaluate_rollout(rows,pred,self.v)
        for text in ['hall hall stranger\nAnswer: hall','hall hall key\nAnswer: hall','hall hall unknown\nAnswer: volcano']:
            self.assertIsNone(parse(text,['Maya','Leo','key'],ROOMS))
