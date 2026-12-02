import unittest
import numpy as np
from scripts.audit_corpus import pack_audit, merged_length
from scripts.audit_kjv import read_verses
from pathlib import Path
import tempfile


class AuditTests(unittest.TestCase):
    def test_unique_interval_union_handles_overlap(self):
        self.assertEqual(merged_length([(1,5),(3,7),(9,10),(1,2)]),7)

    def test_cropped_tail_and_row_start_are_not_targets(self):
        fs=[{'document':'a','source':'one','tokens':np.array([0,1,2,3,4,5])}]
        r=pack_audit(fs,1,3,1,buffer_size=1,refill_size=1)
        c=r['source_counts']['one']
        self.assertEqual(c['target_tokens'],3)
        self.assertEqual(c['target_bos_tokens'],0)
        self.assertEqual(c['discarded_tail_tokens'],2)
        self.assertEqual(c['unique_content_tokens_seen'],3)

    def test_internal_bos_and_epoch_repeats_accounted_separately(self):
        fs=[{'document':'a','source':'one','tokens':np.array([0,1])}]
        r=pack_audit(fs,1,3,2,buffer_size=1,refill_size=1);c=r['source_counts']['one']
        self.assertEqual(c['target_tokens'],6)
        self.assertEqual(c['target_bos_tokens'],2)
        self.assertEqual(c['unique_content_tokens_seen'],1)
        self.assertEqual(c['repeated_content_target_tokens'],3)

    def test_verse_csv_preamble_skipped_and_duplicate_refs_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'b.csv';s='Title\n\nVerse ID,Book Name,Book Number,Chapter,Verse,Text\n1,Genesis,1,1,1,Text\n';p.write_text(s)
            self.assertEqual(read_verses(p)[0]['book'],'Genesis')
            p.write_text(s+'2,Genesis,1,1,1,Repeated\n')
            with self.assertRaisesRegex(ValueError,'Duplicate'):read_verses(p)

if __name__=='__main__':unittest.main()
