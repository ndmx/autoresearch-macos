import unittest
import torch
import multi_object_tracker as m
import multi_object_data as d
from drop_tracker import DropTracker
from lessons.mini_world import Event

class MultiTests(unittest.TestCase):
    def test_all_counts_and_counterfactual_labels(self):
        rows=d.build();self.assertEqual(len(rows),576);self.assertEqual(len({r['id'] for r in rows}),576)
        self.assertEqual(rows,d.build())
        p={r['id']:[dict(previous=['unknown']*(2+len(r['objects'])) if i==0 else r['states'][i-1],event=t,state=r['states'][i],answers=r['answers'][i]) for i,t in enumerate(r['story'].splitlines())] for r in rows}
        s=d.score(rows,p)
        self.assertEqual(s['groups']['overall']['complete_correct'],576)
        self.assertEqual(s['pairs']['both_complete_correct'],288)
    def test_schema_bounds_and_unsupported_events(self):
        for objects in ([],d.OBJECTS+['stone']):
            with self.assertRaises(ValueError):m.validate_schema(d.PEOPLE,objects,d.ROOMS)
        with self.assertRaises(ValueError):m.parse_event('Maya grabs the key.',d.PEOPLE,d.OBJECTS,d.ROOMS)
        with self.assertRaises(ValueError):m.parse_event('Maya drops the stone.',d.PEOPLE,d.OBJECTS,d.ROOMS)
    def test_routing_noninterference_and_no_gold_reads(self):
        # A test double checks routing, not learned correctness; full frozen evaluation does that.
        calls=[];original=m.single.predict_updates
        def fake(model,names,rooms,previous,events):
            calls.extend((n[-1],e) for n,e in zip(names,events))
            return [p.copy() for p in previous],['unknown']*len(previous)
        m.single.predict_updates=fake
        try:
            row=dict(id='x',people=d.PEOPLE,objects=d.OBJECTS,rooms=d.ROOMS,story='Maya moves to the kitchen.\nThe coin is in the kitchen.\nMaya picks up the coin.\nMaya drops the coin.',states='poison',answers='poison',events='poison')
            h=m.rollout(DropTracker(),[row]);self.assertEqual(len(calls),7)
            self.assertEqual([o for o,e in calls[4:]],['coin']*3)
            self.assertEqual(h['x'][-1]['state'],['unknown']*6)
        finally:m.single.predict_updates=original
    def test_shared_carrier_labels(self):
        events=[Event('move','Maya','kitchen')]
        for obj in d.OBJECTS:events += [Event('place',obj,'kitchen'),Event('pick_up','Maya',obj)]
        events += [Event('move','Maya','garden'),Event('drop','Maya','coin'),Event('move','Maya','hall')]
        row=d.materialize(events,d.PEOPLE,d.OBJECTS,d.ROOMS)
        self.assertEqual(row['answers'][-1],dict(key='hall',book='hall',coin='garden',cup='hall'))

if __name__=='__main__':unittest.main()
