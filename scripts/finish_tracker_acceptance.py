"""Complete only unexecuted checks after the recorded acceptance-harness failure."""
import json,shutil,subprocess,sys,time
from datetime import datetime,timezone
from model_tools import ROOT
from run_support import atomic_json,file_digest
from tracker_service import parse_event
from direct_events import messages


def main():
    previous=json.loads((ROOT/'docs/records/tracker-expansion-acceptance.json').read_text())
    prior=ROOT/'runs'/previous['run'];assert file_digest(prior/'run.json')==previous['sha256']
    old=json.loads((prior/'run.json').read_text());assert old['status']=='failed' and len(old['fresh'])==4
    record=ROOT/'docs/records/tracker-expansion-acceptance-completion.json';assert not record.exists()
    run=ROOT/'runs'/('tracker-acceptance-completion-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
    for name in ['tracker_service.py','tracker_journal.py','tracker_runtime.py','track_story.py','finish_tracker_acceptance.py']:
        assert name=='finish_tracker_acceptance.py' or file_digest(ROOT/'scripts'/name)==old['sources'][name],'Implementation changed during acceptance'
        shutil.copy2(ROOT/'scripts'/name,run/name)
    data=ROOT/'data/tracker-expansion-v1';manifest=json.loads((data/'manifest.json').read_text())
    assert file_digest(data/'acceptance.json')==manifest['files']['acceptance.json']
    assert file_digest(ROOT/'docs/TRACKER_EXPANSION_PROTOCOL.md')==manifest['protocol_sha256']
    rows=json.loads((data/'acceptance.json').read_text());start=time.monotonic();meta=dict(status='running',run=run.name,source_sha256=file_digest(__file__),prior=previous,fresh=old['fresh'],resume=[],retention=[],artifacts={})
    def save():
        meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta);atomic_json(record,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json')))
    def read(p):return json.loads(p.read_text())
    def cli(task,journal,label,pause=None):
        out=run/(label+'.json');cmd=[sys.executable,str(ROOT/'scripts/track_story.py'),str(task),'--journal',str(journal),'--output',str(out)]
        if pause:cmd+=['--pause-after',str(pause)]
        cp=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=min(300,1200-(time.monotonic()-start)));(run/(label+'.log')).write_text(cp.stdout+cp.stderr)
        assert cp.returncode in (0,2) and out.exists(),cp.stderr
        meta['artifacts'][out.name]=file_digest(out);return read(out)
    def compare(a,b,original,c=None):
        equivalent=b['status']==original['status'] and b['entries']==original['entries'] and b['snapshot']==original['snapshot'] and b.get('answers')==original.get('answers') and b.get('rejected')==original.get('rejected') and b['tokens_consumed']==original['tokens_consumed']
        return dict(equivalent=equivalent,completed=b['status']=='completed',reused_events=b['reused_events'],new_calls=b['new_model_calls'],complete_replay_without_model=bool(c and not c['model_loaded'] and c['new_model_calls']==0 and c['answers']==original['answers']))
    save()
    try:
        row=rows[0];id=row['id'];a=read(prior/(id+'-paused.json'));b=read(prior/(id+'-resumed.json'));original=read(prior/(id+'-full.json'))
        assert a['status']=='paused' and b['status']=='invalid_event'
        # Already executed; do not regenerate the failed event or retry its journal.
        meta['resume'].append(dict(id=id,**compare(a,b,original)));save()
        row=rows[1];id=row['id'];original=read(prior/(id+'-full.json'));task=run/(id+'-task.json');atomic_json(task,row['task']);journal=run/(id+'-journal.json')
        a=cli(task,journal,id+'-paused',5);b=cli(task,journal,id+'-resumed');c=cli(task,journal,id+'-replayed') if b['status']=='completed' else None
        meta['resume'].append(dict(id=id,**compare(a,b,original,c)));save();print('RESUME',meta['resume'],flush=True)
        from tracker_runtime import Extractor
        engine=Extractor();meta['model']=engine.identity
        olddata=ROOT/'data/direct-events-v1';oldmanifest=read(olddata/'manifest.json');assert file_digest(olddata/'heldout.json')==oldmanifest['files']['heldout.json'];shutil.copy2(olddata/'heldout.json',run/'retention.json')
        for row in read(olddata/'heldout.json'):
            assert time.monotonic()-start<1200;engine.reset(42);text=engine(messages(row['sentence'],row['entities']))
            try:event=parse_event(text,row['entities'])
            except (ValueError,TypeError,KeyError):event=None
            meta['retention'].append(dict(id=row['id'],correct=event==row['event'],event=event,generations=engine.generations));meta['memory']=engine.memory;save()
        meta.update(status='completed',gate_passed=False);save();print('FINISHED retention',sum(x['correct'] for x in meta['retention']),'/64; fresh gate remains failed',flush=True)
    except BaseException as exc:meta.update(status='failed',error=repr(exc));save();raise
if __name__=='__main__':main()
