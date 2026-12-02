import copy
import json
from pathlib import Path
import tempfile
import unittest

from scripts.build_mini_world import audit, build, write_dataset
from scripts.evaluate_mini_world import load_split, read_predictions, score


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.rows = build(train_size=50, category_size=5)

    def test_reproducible_and_seed_sensitive(self):
        self.assertEqual(self.rows, build(train_size=50, category_size=5))
        self.assertNotEqual(self.rows, build(seed=7, train_size=50, category_size=5))

    def test_split_contract_and_replayed_labels(self):
        audit(self.rows)
        self.assertEqual(len(self.rows), 90)
        for split in ('dev', 'test'):
            for category in ('familiar', 'reserved_pair', 'long', 'unknown'):
                self.assertEqual(sum(r['split'] == split and r['category'] == category
                                     for r in self.rows), 5)

    def test_corrupt_label_and_duplicates_rejected(self):
        bad = copy.deepcopy(self.rows)
        bad[0]['answer'] = 'wrong'
        with self.assertRaises(AssertionError):
            audit(bad)
        with self.assertRaises(AssertionError):
            audit(self.rows + [self.rows[0]])

    def test_files_roundtrip_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'dataset'
            write_dataset(path, self.rows, 20260925, 50, 5)
            self.assertEqual(load_split(path, 'dev'), [r for r in self.rows if r['split'] == 'dev'])
            with self.assertRaises(FileExistsError):
                write_dataset(path, self.rows, 20260925, 50, 5)
            with (path / 'dev.jsonl').open('ab') as stream:
                stream.write(b'\n')
            with self.assertRaises(ValueError):
                load_split(path, 'dev')

    def test_exact_scoring_and_complete_ids(self):
        predictions = {r['id']: ' ' + r['answer'] + '\n' for r in self.rows}
        self.assertEqual(score(self.rows, predictions)['overall']['accuracy'], 1)
        predictions[self.rows[0]['id']] = 'The answer is ' + self.rows[0]['answer']
        self.assertEqual(score(self.rows, predictions)['overall']['correct'], 89)
        del predictions[self.rows[0]['id']]
        with self.assertRaises(ValueError):
            score(self.rows, predictions)

    def test_duplicate_predictions_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'predictions.jsonl'
            row = json.dumps({'id': 'a', 'answer': 'hall'}) + '\n'
            path.write_text(row * 2)
            with self.assertRaises(ValueError):
                read_predictions(path)


if __name__ == '__main__':
    unittest.main()
