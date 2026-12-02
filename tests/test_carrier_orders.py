import copy
import unittest
from collections import Counter
from scripts.build_carrier_orders import build, audit
from scripts.build_carrier_curriculum import build as original, HELDOUT_ROLES


class CarrierOrderTests(unittest.TestCase):
    def test_preserves_dev_and_original_train_with_balanced_legal_pairs(self):
        rows = build(); audit(rows)
        self.assertEqual(rows, build())
        self.assertEqual([r for r in rows if r['split'] == 'dev'], [r for r in original() if r['split'] == 'dev'])
        train = [r for r in rows if r['split'] == 'train']
        self.assertEqual(Counter(r['setup_order'] for r in train), {'move_first': 336, 'other_first': 336})
        self.assertFalse({(r['carrier'], r['other']) for r in train} & HELDOUT_ROLES)
        self.assertEqual(Counter(r['answer'] for r in train), {'kitchen': 224, 'garden': 224, 'hall': 224})

    def test_rejects_label_changes_and_duplicate_or_missing_augmentation(self):
        rows = build()
        bad = copy.deepcopy(rows); bad[-1]['answer'] = 'unknown'
        for candidate in (bad, rows+[rows[-1]], rows[:-1]):
            with self.assertRaises(AssertionError):
                audit(candidate)

    def test_rejects_heldout_order_or_role_in_training(self):
        rows = build()
        bad_order = copy.deepcopy(rows); bad_order[-1]['setup_order'] = 'place_first'
        bad_role = copy.deepcopy(rows); bad_role[-1]['carrier'], bad_role[-1]['other'] = sorted(HELDOUT_ROLES)[0]
        for candidate in (bad_order, bad_role):
            with self.assertRaises(AssertionError):
                audit(candidate)
