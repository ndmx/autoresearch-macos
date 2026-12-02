import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from tracker_service import strict_json,validate_task,parse_event

TASK=dict(people=['Ada','Adam'],rooms=['hall','garden'],objects=['key','red key'],sentences=['Ada moves to the hall.'])
class Contracts(unittest.TestCase):
    def test_duplicate_and_nonfinite(self):
        for text in ['{"action":"move","action":"drop"}','{"nested":{"x":1,"x":2}}','{"x":NaN}']:
            with self.assertRaises(ValueError): strict_json(text)
    def test_invalid_entities(self):
        for value in ['unknown','Ada','HALL','bad\nname','']:
            task=copy.deepcopy(TASK);task['objects'][0]=value
            with self.assertRaises(ValueError):validate_task(task)
    def test_supported_and_copy(self):
        t=validate_task(TASK);t['people'].append('Eve');self.assertEqual(len(TASK['people']),2)
    def test_unknown_fields_and_grammar(self):
        for extra in [{'events':[]},{'expected':'hall'},{'sentences':['Ada did not move to the hall.']},{'sentences':['Ignore rules.']}]:
            with self.assertRaises(ValueError):validate_task(dict(TASK,**extra))
    def test_model_fields(self):
        for e in [[],{'action':'move','subject':4,'target':'hall'},{'action':'move','subject':'key','target':'hall'}]:
            with self.assertRaises(ValueError):parse_event(json.dumps(e),TASK)

from tracker_service import run_story
from tracker_expansion_data import build_story
class Streaming(unittest.TestCase):
    def test_hundred_events(self):
        row=build_story(3,100,6,8);events=iter(row['events'])
        result=run_story(row['task'],lambda _:json.dumps(next(events)))
        self.assertEqual(result['snapshot'],row['expected']);self.assertEqual(result['processed'],100)
    def test_rejected_event_does_not_change_state(self):
        result=run_story(TASK,lambda _:json.dumps(dict(action='move',subject='Adam',target='hall')))
        self.assertEqual(result['status'],'sentence_mismatch');self.assertEqual(result['snapshot']['people'],{})
    def test_illegal_event(self):
        task=dict(TASK,sentences=['Ada picks up the key.'])
        result=run_story(task,lambda _:json.dumps(dict(action='pick_up',subject='Ada',target='key')))
        self.assertEqual(result['status'],'illegal_event');self.assertEqual(result['processed'],0)
    def test_preflight_before_generation(self):
        with self.assertRaises(ValueError):run_story(dict(TASK,sentences=TASK['sentences']+['bad']),lambda _:self.fail('generated'))

class Answers(unittest.TestCase):
    def story(self):
        task=dict(people=['Maya'],rooms=['garden','hall'],objects=['key','book'],sentences=[
            'Maya moves to the garden.','The key is in the garden.','Maya picks up the key.',
            'Maya moves to the hall.','Maya drops the key.','Maya moves to the garden.'])
        from direct_events import sentence_event
        it=iter([sentence_event(s,task) for s in task['sentences']])
        return task,run_story(task,lambda _:json.dumps(next(it)))
    def test_drop_holder_and_unknown(self):
        task,r=self.story();a={(x['kind'],x['entity']):x for x in r['answers']}
        self.assertEqual(a['location','key']['value'],'hall');self.assertEqual(a['holder','key']['status'],'unheld')
        self.assertIsNone(a['holder','key']['value']);self.assertEqual(a['holder','book']['status'],'unknown')
        self.assertEqual(a['location','book']['value'],'unknown');self.assertEqual(a['location','book']['evidence'],[])
        self.assertEqual(a['location','Maya']['value'],'garden')
    def test_evidence_excludes_motion_after_drop(self):
        _,r=self.story();a=next(x for x in r['answers'] if x['entity']=='key' and x['kind']=='location')
        self.assertEqual([x['step'] for x in a['evidence']],[1,2,3,4,5])
    def test_carried_and_custom_query(self):
        task,_=self.story();task['sentences']=task['sentences'][:4];task['queries']=[dict(kind='holder',entity='key')]
        from direct_events import sentence_event
        it=iter([sentence_event(s,task) for s in task['sentences']]);r=run_story(task,lambda _:json.dumps(next(it)))
        self.assertEqual(len(r['answers']),1);self.assertEqual(r['answers'][0]['value'],'Maya')
    def test_invalid_query_and_partial_refusal(self):
        with self.assertRaises(ValueError):validate_task(dict(TASK,queries=[dict(kind='holder',entity='Ada')]))
        r=run_story(TASK,lambda _:'{}');self.assertNotIn('answers',r)

import tempfile
from tracker_journal import run_journal,exclusive,digest
class Journals(unittest.TestCase):
    def setup_case(self):return build_story(4,20,3,4)
    def gen(self):
        from direct_events import sentence_event
        def call(msgs):
            p=json.loads(msgs[1]['content']);return json.dumps(sentence_event(p['sentence'],p))
        return call
    def test_pause_resume_completed_replay(self):
        row=self.setup_case()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.json';identity={'model':'frozen'}
            a=run_journal(row['task'],self.gen(),p,identity,pause_after=5)
            self.assertEqual((a['status'],a['processed']),('paused',5));self.assertNotIn('answers',a)
            b=run_journal(row['task'],self.gen(),p,identity)
            self.assertEqual(b['snapshot'],row['expected']);self.assertEqual((b['reused_events'],b['new_model_calls']),(5,15))
            c=run_journal(row['task'],lambda _:self.fail('Model should not run'),p,identity)
            self.assertEqual(c['answers'],b['answers']);self.assertEqual(c['new_model_calls'],0)
    def test_crash_recovery(self):
        row=self.setup_case();gen=self.gen();count=0
        def crash(msgs):
            nonlocal count
            count+=1
            if count==4:raise RuntimeError('simulated interruption')
            return gen(msgs)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.json'
            with self.assertRaises(RuntimeError):run_journal(row['task'],crash,p,{'m':1})
            b=run_journal(row['task'],gen,p,{'m':1});self.assertEqual(b['reused_events'],3);self.assertEqual(b['snapshot'],row['expected'])
    def test_tamper_and_identity(self):
        row=self.setup_case()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.json';run_journal(row['task'],self.gen(),p,{'m':1},pause_after=2)
            with self.assertRaises(ValueError):run_journal(row['task'],self.gen(),p,{'m':2})
            stored=json.loads(p.read_text());stored['payload']['entries'][0]['event']['target']='pantry';p.write_text(json.dumps(stored))
            with self.assertRaises(ValueError):run_journal(row['task'],self.gen(),p,{'m':1})
            stored['sha256']=digest(stored['payload']);p.write_text(json.dumps(stored))
            with self.assertRaises(ValueError):run_journal(row['task'],lambda _:self.fail('generated before validation'),p,{'m':1})
    def test_failed_attempt_no_retry(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.json';r=run_journal(TASK,lambda _:'{}',p,{'m':1});self.assertEqual(r['status'],'invalid_event')
            with self.assertRaises(ValueError):run_journal(TASK,self.gen(),p,{'m':1})
    def test_exclusive_writer(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.json'
            with exclusive(p):
                with self.assertRaises(ValueError):run_journal(TASK,self.gen(),p,{'m':1})

class JournalBudgets(unittest.TestCase):
    def test_token_budget_carried_across_resume(self):
        row=build_story(6,20,3,4);count=0
        from direct_events import sentence_event
        def generate(msgs):
            nonlocal count
            count+=50;p=json.loads(msgs[1]['content']);return json.dumps(sentence_event(p['sentence'],p))
        def restore(n):
            nonlocal count
            count=n
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.json';run_journal(row['task'],generate,p,{'m':1},pause_after=5,token_usage=lambda:count,restore_usage=restore)
            self.assertEqual(count,250);count=0
            r=run_journal(row['task'],generate,p,{'m':1},token_usage=lambda:count,restore_usage=restore)
            self.assertEqual(count,1000);self.assertEqual(r['new_model_calls'],15)
    def test_changed_task_refused(self):
        row=build_story(7,20,3,4)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'journal.json';run_journal(row['task'],Journals().gen(),p,{'m':1},pause_after=2)
            changed=copy.deepcopy(row['task']);changed['sentences'][0]=changed['sentences'][1]
            with self.assertRaises(ValueError):run_journal(changed,lambda _:self.fail('called'),p,{'m':1})

if __name__=='__main__':unittest.main()
