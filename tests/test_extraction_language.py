import copy,unittest
import extraction_language as lang
import curated_tracking as ct

class LanguageTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.pack=lang.build()
 def test_semantics_and_holdouts(self):
  a=lang.audit(self.pack)
  self.assertEqual(a['training_events'],5712)
  for c in ('syntax','lexical','both_new'):self.assertEqual(a['development'][c]['training_seen_prompts'],0)
  self.assertEqual(len(self.pack['train']),672);self.assertEqual(len(self.pack['dev']),480)
 def test_target_sequence_unchanged(self):
  self.assertEqual([t['target'] for t in ct.extraction_items(self.pack['train'])],[t['target'] for t in ct.extraction_items(ct.build()['train'])])
 def test_inference_ignores_gold(self):
  rows=copy.deepcopy(self.pack['dev']);expected=lang.observations(rows)
  for r in rows:r.update(events=None,states=None,answer='POISON',canonical=None)
  self.assertEqual(lang.observations(rows),expected)
 def test_old_diagnostics_preserved(self):
  old={r['id']:r for r in ct.build()['dev']}
  for r in self.pack['dev']:
   if r['category'].startswith('old_'):
    self.assertEqual(r['story'],old[r['id']]['story']);self.assertEqual(r['events'],old[r['id']]['events'])
 def test_pairs_only_change_final_actor(self):
  for rows in self.pack.values():
   pairs={}
   for r in rows:pairs.setdefault(r['pair_id'],[]).append(r)
   for a,b in pairs.values():
    self.assertEqual(a['story'].splitlines()[:-1],b['story'].splitlines()[:-1])
    self.assertNotEqual(a['answer'],b['answer'])

if __name__=='__main__':unittest.main()
