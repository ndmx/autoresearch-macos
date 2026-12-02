import copy
import unittest
from scripts.build_carrier_orders import build
from scripts.build_mini_world import PEOPLE, ROOMS, OBJECTS
from scripts.build_tracking_teaching_pack import teaching_example


class TeachingPackTests(unittest.TestCase):
    def setUp(self):
        self.rows = [r for r in build() if r['split'] == 'train']
        self.vocabulary = {'people': PEOPLE, 'rooms': ROOMS, 'objects': OBJECTS}

    def test_both_pair_members_follow_carrier_and_keep_state_out_of_prompt(self):
        for row in self.rows:
            example = teaching_example(row, self.vocabulary)
            self.assertEqual(example['verified_state']['holder'], row['carrier'])
            self.assertEqual(example['verified_state']['object_room'], row['answer'])
            self.assertEqual(example['messages'][1]['content'], row['story']+'\nQuestion: '+row['question'])
            self.assertEqual(example['messages'][2]['content'],
                             f"Holder: {row['carrier']}\nHolder room: {row['answer']}\nAnswer: {row['answer']}")

    def test_rejects_evaluation_bad_labels_and_story_mismatch(self):
        for field, value in [('split', 'dev'), ('answer', 'unknown'), ('story', 'Invented facts')]:
            row = copy.deepcopy(self.rows[0]); row[field] = value
            with self.assertRaises(ValueError):
                teaching_example(row, self.vocabulary)
