import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from tracker_history import query_history
from tracker_journal import run_journal,digest
from direct_events import sentence_event
class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'journal.json'
        self.task=dict(people=['Leo','Maya'],rooms=['hall','garden'],objects=['key','book'],sentences=[
        'Leo moves to the hall.','Maya moves to the hall.','The key is in the hall.',
        'Leo picks up the key.','Leo drops the key.','Maya picks up the key.',
        'Maya moves to the garden.','Maya drops the key.','Maya moves to the hall.',
        'Leo moves to the garden.','Leo picks up the key.','Leo drops the key.',
        'Maya moves to the garden.','Maya picks up the key.'])
        def generate(msgs):
            p=json.loads(msgs[1]['content']);return json.dumps(sentence_event(p['sentence'],p))
        self.generate=generate;run_journal(self.task,generate,self.path,{'m':'fixture'})
    def q(self,**kw):return query_history(self.task,self.path,kw)
    def test_initial_and_unknown(self):
        self.assertEqual(self.q(kind='location',entity='key',at_step=0)['value'],'unknown')
        self.assertEqual(self.q(kind='holder',entity='book')['status'],'unknown')
    def test_carried_motion_and_drop(self):
        self.assertEqual(self.q(kind='location',entity='key',at_step=7)['value'],'garden')
        self.assertEqual(self.q(kind='holder',entity='key',at_step=7)['value'],'Maya')
        a=self.q(kind='location',entity='key',at_step=9);self.assertEqual(a['value'],'garden');self.assertNotIn(9,[r['step'] for r in a['evidence']])
        self.assertEqual(self.q(kind='holder',entity='key',at_step=8)['status'],'unheld')
    def test_before_event(self):
        self.assertEqual(self.q(kind='holder',entity='key',before_step=6)['status'],'unheld')
    def test_latest_previous_distinct(self):
        a=self.q(kind='previous_holder',entity='key',before_person='Maya');self.assertEqual(a['value'],'Leo');self.assertEqual([r['step'] for r in a['evidence']],[11,14])
        b=self.q(kind='previous_holder',entity='key',before_person='Maya',at_step=6);self.assertEqual([r['step'] for r in b['evidence']],[4,6])
    def test_no_previous_or_no_pickup(self):
        self.assertEqual(self.q(kind='previous_holder',entity='key',before_person='Leo',at_step=4)['reason'],'no_previous_known_holder')
        self.assertEqual(self.q(kind='previous_holder',entity='book',before_person='Maya')['reason'],'requested_pickup_not_observed')
    def test_future_and_ambiguous_time_refused(self):
        for kw in [dict(at_step=15),dict(at_step=True),dict(at_step=2,before_step=3)]:
            with self.assertRaises(ValueError):self.q(kind='location',entity='key',**kw)
    def test_partial_and_read_only(self):
        other=Path(self.tmp.name)/'partial.json';run_journal(self.task,self.generate,other,{'m':'fixture'},pause_after=4);before=other.read_bytes()
        a=query_history(self.task,other,dict(kind='holder',entity='key',at_step=4));self.assertFalse(a['full_story_complete']);self.assertEqual(a['value'],'Leo');self.assertEqual(before,other.read_bytes())
        with self.assertRaises(ValueError):query_history(self.task,other,dict(kind='location',entity='key',at_step=5))
    def test_rehashed_tampering_still_rejected(self):
        env=json.loads(self.path.read_text());env['payload']['entries'][0]['event']['target']='garden';env['sha256']=digest(env['payload']);self.path.write_text(json.dumps(env))
        with self.assertRaises(ValueError):self.q(kind='location',entity='key')
    def test_bound_model_tool(self):
        from tracker_history import HistoryTool
        result=HistoryTool(self.task,self.path).dispatch(dict(tool='history',arguments=dict(kind='holder',entity='key',at_step=7)))
        self.assertTrue(result['ok']);self.assertEqual(result['result']['value'],'Maya')
    def test_model_cannot_choose_journal(self):
        from tracker_history import HistoryTool
        result=HistoryTool(self.task,self.path).dispatch(dict(tool='history',arguments=dict(kind='location',entity='key',journal='/another/file')))
        self.assertFalse(result['ok'])
if __name__=='__main__':unittest.main()
