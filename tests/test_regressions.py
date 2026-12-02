"""Regression checks without downloads or model training.

Run from the repository root: uv run --frozen python -m unittest discover -s tests
"""
import ast
import contextlib
import io
import json
import math
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch


import prepare

ROOT = Path(__file__).resolve().parents[1]


@contextlib.contextmanager
def working_directory(path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.corpus = self.root / 'corpus.txt'
        self.tokens = self.root / 'tokenizer'
        self.data = self.root / 'data'
        for key, value in [('CUSTOM_CORPUS', str(self.corpus)),
                           ('TOKENIZER_DIR', str(self.tokens)),
                           ('DATA_DIR', str(self.data))]:
            mock = patch.object(prepare, key, value)
            mock.start()
            self.addCleanup(mock.stop)

    def test_missing_corpus_rejected_by_document_loader(self):
        with self.assertRaisesRegex(FileNotFoundError, 'Restore this file'):
            next(prepare._document_batches('train'))

    def test_missing_corpus_rejected_by_tokenizer_input(self):
        with self.assertRaises(FileNotFoundError):
            next(prepare.text_iterator())

    def test_cached_tokenizer_does_not_hide_missing_corpus(self):
        self.tokens.mkdir()
        for name in ['tokenizer.pkl', 'token_bytes.pt']:
            (self.tokens / name).touch()
        with self.assertRaises(FileNotFoundError):
            prepare.train_tokenizer()

    def test_missing_corpus_cli_does_not_download_or_create_cache(self):
        with working_directory(self.root), patch.object(sys, 'argv', ['prepare.py']), \
             patch('requests.get') as download, \
             patch('os.makedirs') as mkdir, \
             contextlib.redirect_stderr(io.StringIO()) as errors:
            with self.assertRaises(SystemExit) as raised:
                runpy.run_path(str(ROOT / 'prepare.py'), run_name='__main__')
        self.assertEqual(raised.exception.code, 2)
        self.assertIn('Custom corpus not found', errors.getvalue())
        download.assert_not_called()
        mkdir.assert_not_called()

    def test_empty_custom_splits_fail_instead_of_spinning(self):
        self.corpus.write_text(' ' * 100)
        for split in ['train', 'val']:
            with self.subTest(split=split), self.assertRaisesRegex(ValueError, 'no documents'):
                next(prepare._document_batches(split))

    def test_custom_documents_do_not_require_parquet_cache(self):
        raw = 'a' * 95 + 'b' * 5
        self.corpus.write_text(raw)
        self.assertEqual(next(prepare._document_batches('train')), (['a' * 95], 1))
        self.assertEqual(next(prepare._document_batches('val')), (['b' * 5], 1))
        self.assertEqual(list(prepare.text_iterator()), ['a' * 95])
        self.assertFalse(self.data.exists())

    def test_custom_tokenizer_reaches_training_without_parquet_cache(self):
        self.corpus.write_text('hello world\n\n' * 100)
        # Stop at the native BPE boundary; no tokenizer work is needed to prove
        # that a missing unrelated parquet directory no longer blocks startup.
        with patch.object(prepare.rustbpe, 'Tokenizer', side_effect=RuntimeError('BPE reached')):
            with self.assertRaisesRegex(RuntimeError, 'BPE reached'):
                prepare.train_tokenizer()
        self.assertFalse(self.data.exists())

    def test_validation_only_parquet_rejected_for_training(self):
        self.data.mkdir()
        (self.data / prepare.VAL_FILENAME).touch()
        with patch.object(prepare, 'CUSTOM_CORPUS', None):
            with self.assertRaisesRegex(ValueError, 'No training shards'):
                next(prepare._document_batches('train'))

    def test_explicit_parquet_mode_yields_training_documents(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        self.data.mkdir()
        pq.write_table(pa.table({'text': ['training example']}), self.data / 'shard_00000.parquet')
        pq.write_table(pa.table({'text': ['validation example']}), self.data / prepare.VAL_FILENAME)
        with patch.object(prepare, 'CUSTOM_CORPUS', None):
            self.assertEqual(next(prepare._document_batches('train')), (['training example'], 1))
            self.assertEqual(next(prepare._document_batches('val')), (['validation example'], 1))


class TrainingAndAnalysisTests(unittest.TestCase):
    def test_loss_fast_fail_handles_nan_explosion_and_normal_loss(self):
        # Exercise the actual guard without importing/executing the training loop.
        tree = ast.parse((ROOT / 'train.py').read_text())
        guards = [n for n in ast.walk(tree) if isinstance(n, ast.If)
                  and isinstance(n.test, (ast.Compare, ast.BoolOp))
                  and any(isinstance(x, ast.Name) and x.id == 'train_loss_f'
                          for x in ast.walk(n.test))]
        self.assertEqual(len(guards), 1)
        code = compile(ast.Expression(guards[0].test), 'train.py', 'eval')
        for loss, expected in [(float('nan'), True), (float('inf'), True),
                               (101.0, True), (2.5, False), (100.0, False)]:
            with self.subTest(loss=loss):
                self.assertEqual(eval(code, {'math': math, 'train_loss_f': loss}), expected)



if __name__ == '__main__':
    unittest.main()
