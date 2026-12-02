import unittest
from scripts.probe_mini_world_rules import build_pairs,summarize
from scripts.build_mini_world import PEOPLE,OBJECTS,ROOMS,RESERVED


class RuleProbeTests(unittest.TestCase):
    def test_pairs_differ_by_one_event_with_balanced_different_labels(self):
        rows=build_pairs({'people':PEOPLE,'objects':OBJECTS,'rooms':ROOMS,'reserved_pickup_pairs':RESERVED})
        self.assertEqual(len(rows),1008)
        for a,b in zip(rows[::2],rows[1::2]):
            self.assertEqual(a['pair_id'],b['pair_id'])
            self.assertEqual(len(a['events']),len(b['events']))
            self.assertEqual(sum(x!=y for x,y in zip(a['events'],b['events'])),1)
            self.assertNotEqual(a['answer'],b['answer'])
            self.assertNotIn(a['last_room'],(a['answer'],b['answer']))
        truth=summarize(rows,{r['id']:r['answer'] for r in rows})
        self.assertEqual(truth['overall']['pair_accuracy'],1)
        constant=summarize(rows,{r['id']:'hall' for r in rows})
        self.assertEqual(constant['overall']['both_correct'],0)
        shortcut=summarize(rows,{r['id']:r['carrier_final_room'] for r in rows})
        self.assertEqual(shortcut['carrier_move']['pair_accuracy'],1)
        self.assertEqual(shortcut['drop_vs_carry']['pair_accuracy'],0)
