from collections import Counter
import copy
import unittest
from scripts.build_carrier_curriculum import build,audit,HELDOUT_ROLES


class CarrierCurriculumTests(unittest.TestCase):
    def test_legal_balanced_unique_pairs_with_true_holdouts(self):
        rows=build();audit(rows)
        self.assertEqual(rows,build())
        self.assertEqual(Counter(r['category'] for r in rows),{'carrier_move':336,'heldout_roles':168,'heldout_order':336,'heldout_both':168})
        for category in {r['category'] for r in rows}:
            counts=Counter(r['answer'] for r in rows if r['category']==category)
            self.assertEqual(len(set(counts.values())),1)
        train=[r for r in rows if r['split']=='train']
        self.assertFalse({(r['carrier'],r['other']) for r in train} & HELDOUT_ROLES)
        self.assertEqual({r['setup_order'] for r in train},{'move_first'})

    def test_audit_rejects_bad_labels_and_duplicate_stories(self):
        rows=build();bad=copy.deepcopy(rows);bad[0]['answer']='unknown'
        with self.assertRaises(AssertionError):audit(bad)
        with self.assertRaises(AssertionError):audit(rows+[rows[0]])
