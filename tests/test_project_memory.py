import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace

from project_memory import Claim, Notebook

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'examples/project-memory/notebook.json'


class ProjectMemoryTests(unittest.TestCase):
    def setUp(self):
        self.book = Notebook.load(FIXTURE)

    def query(self, **kwargs):
        args = dict(subject='Atlas', key='owner', valid_on='2026-09-03')
        args.update(kwargs)
        return self.book.query(**args)

    def test_corrected_past_with_original_evidence(self):
        answer = self.query()
        self.assertEqual(answer['value'], 'Leo')
        evidence = answer['evidence'][0]
        self.assertEqual(evidence['claim']['id'], 'n4')
        self.assertEqual(evidence['correction_history'][0]['id'], 'n1')

    def test_knowledge_cutoff_excludes_later_correction(self):
        answer = self.query(known_on='2026-09-03')
        self.assertEqual(answer['value'], 'Maya')
        self.assertEqual([e['claim']['id'] for e in answer['evidence']], ['n1'])
        self.assertEqual(self.query(known_on='2026-09-05')['value'], 'Leo')

    def test_validity_boundary_and_real_change(self):
        self.assertEqual(self.query(valid_on='2026-09-09')['value'], 'Leo')
        self.assertEqual(self.query(valid_on='2026-09-10')['value'], 'Nora')
        self.assertEqual(self.query(valid_on='2026-09-10', known_on='2026-09-09')['status'], 'unknown')

    def test_conflict_not_latest_wins(self):
        answer = self.query(key='hosting', known_on='2026-09-03')
        self.assertEqual(answer['status'], 'conflict')
        self.assertIsNone(answer['value'])
        self.assertEqual(answer['alternatives'], ['Cloudflare', 'Firebase'])
        self.assertEqual([e['claim']['id'] for e in answer['evidence']], ['n2', 'n3'])

    def test_correction_resolves_conflict_retains_agreeing_sources(self):
        answer = self.query(key='hosting')
        self.assertEqual(answer['value'], 'Cloudflare')
        self.assertEqual([e['claim']['id'] for e in answer['evidence']], ['n2', 'n5'])

    def test_unknown_has_no_evidence(self):
        for fields in [dict(subject='Other'), dict(key='budget'),
                       dict(valid_on='2026-08-31'), dict(known_on='2026-08-31')]:
            with self.subTest(fields=fields):
                answer = self.query(**fields)
                self.assertEqual(answer['status'], 'unknown')
                self.assertIsNone(answer['value'])
                self.assertEqual(answer['evidence'], [])

    def test_correction_chain_and_competing_corrections(self):
        correction = replace(self.book.claims[3], id='n7', value='Sam',
                             corrects='n4', recorded_on='2026-09-11')
        self.book.add(correction)
        answer = self.query()
        self.assertEqual(answer['value'], 'Sam')
        self.assertEqual([c['id'] for c in answer['evidence'][0]['correction_history']], ['n4', 'n1'])
        self.book.add(replace(correction, id='n8', value='Jo', corrects='n4'))
        self.assertEqual(self.query()['status'], 'conflict')

    def test_invalid_append_does_not_mutate(self):
        original = self.book.claims
        for change in [dict(id='n1'), dict(id='new', recorded_on='2026-08-01'),
                       dict(id='new', corrects='missing'),
                       dict(id='new', corrects='n1'),
                       dict(id='new', corrects='n6', subject='Other')]:
            with self.subTest(change=change):
                with self.assertRaises(ValueError):
                    self.book.add(replace(original[-1], **change))
                self.assertEqual(self.book.claims, original)

    def test_invalid_dates_and_blank_values(self):
        for fields in [dict(valid_from='2026-02-30'), dict(valid_to='2026-09-01'),
                       dict(recorded_on='20260901'), dict(value=' '), dict(corrects=2)]:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                replace(self.book.claims[0], **fields)
        with self.assertRaises(ValueError):
            self.query(valid_on='today')

    def test_returned_evidence_cannot_mutate_memory(self):
        answer = self.query()
        answer['evidence'][0]['claim']['value'] = 'Changed'
        self.assertEqual(self.query()['value'], 'Leo')

    def test_malformed_files_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.json'
            for raw in ['{}', '[null]', '[{"id":"a","id":"b"}]', '[{"surprise":true}]']:
                path.write_text(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    Notebook.load(path)

    def test_cli_persistence_and_read_only(self):
        before = FIXTURE.read_bytes()
        command = [sys.executable, str(ROOT / 'scripts/query_project_memory.py'), str(FIXTURE),
                   '--subject', 'Atlas', '--key', 'owner', '--valid-on', '2026-09-03']
        for extra, expected in [([], 'Leo'), (['--known-on', '2026-09-03'], 'Maya')]:
            output = subprocess.run(command + extra, check=True, capture_output=True, text=True)
            self.assertEqual(json.loads(output.stdout)['value'], expected)
        self.assertEqual(FIXTURE.read_bytes(), before)
        bad = subprocess.run(command + ['--known-on', 'today'], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertIn('Invalid memory request', bad.stderr)


if __name__ == '__main__':
    unittest.main()
