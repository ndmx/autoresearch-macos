"""Frozen CLI, replay and retention acceptance; serial GPU processes only."""
import json,os,shutil,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
from model_tools import ROOT
from run_support import atomic_json,file_digest
from tracker_service import parse_event
from direct_events import messages


def main():
    data=ROOT/'data/tracker-expansion-v1';manifest=json.loads((data/'manifest.json').read_text())
    assert file_digest(ROOT/'docs/TRACKER_EXPANSION_PROTOCOL.md')==manifest['protocol_sha256']
    assert file_digest(data/'acceptance.json')==manifest['files']['acceptance.json']
    record=ROOT/'docs/records/tracker-expansion-acceptance.json';assert not record.exists()
    run=ROOT/'runs'/('tracker-acceptance-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
    sources=[ROOT/'scripts'/n for n in ['tracker_service.py','tracker_journal.py','tracker_runtime.py','track_story.py','run_tracker_acceptance.py','direct_events.py','native_final.py']]+[ROOT/'lessons/mini_world.py',ROOT/'docs/TRACKER_EXPANSION_PROTOCOL.md',data/'manifest.json',data/'acceptance.json']
    for p in sources:shutil.copy2(p,run/p.name)
    start=time.monotonic();meta=dict(status='running',run=run.name,sources={p.name:file_digest(p) for p in sources},fresh=[],resume=[],retention=[])
    def save():
        meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta);atomic_json(record,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),fresh_correct=sum(x['correct'] for x in meta['fresh']),resume_correct=sum(x['correct'] for x in meta['resume']),retention_correct=sum(x['correct'] for x in meta['retention'])))
    def cli(task_file,journal,label,pause=None):
        remaining=1200-(time.monotonic()-start);assert remaining>0,'Phase time cap'
        output=run/(label+'.json');command=[sys.executable,str(ROOT/'scripts/track_story.py'),str(task_file),'--journal',str(journal),'--output',str(output)]
        if pause:command+=['--pause-after',str(pause)]
        cp=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=min(300,remaining))
        (run/(label+'.log')).write_text(cp.stdout+cp.stderr)
        assert cp.returncode in (0,2) and output.exists(),f'CLI failed: {cp.stderr}'
        result=json.loads(output.read_text());meta.setdefault('artifacts',{})[output.name]=file_digest(output);return result
    def correct(result,row):
        events=[e['event'] for e in result['entries']];assert events==row['events'][:len(events)],'Wrong event applied'
        if result['status']!='completed':return False
        if events!=row['events'] or result['snapshot']!=row['expected']:return False
        for answer in result['answers']:
            e=answer['entity'];kind=answer['kind'];state=row['expected']
            expected=state['locations'][e] if kind=='location' else state['carried_by'].get(e)
            status=('unknown' if expected=='unknown' else 'known') if kind=='location' else ('held' if expected else ('unheld' if e in state['loose_objects'] else 'unknown'))
            if answer['value']!=expected or answer['status']!=status:return False
            for ref in answer['evidence']:assert ref['sentence']==row['task']['sentences'][ref['step']-1]
        return len(result['answers'])==len(row['task']['people'])+2*len(row['task']['objects'])
    save()
    try:
        rows=json.loads((data/'acceptance.json').read_text());full=[]
        for row in rows:
            task_file=run/(row['id']+'-task.json');atomic_json(task_file,row['task'])
            result=cli(task_file,run/(row['id']+'-full-journal.json'),row['id']+'-full');full.append(result)
            meta['fresh'].append(dict(id=row['id'],correct=correct(result,row),status=result['status']));save();print('FRESH',row['id'],meta['fresh'][-1]['correct'],flush=True)
        for row,original in zip(rows[:2],full[:2]):
            task_file=run/(row['id']+'-task.json');journal=run/(row['id']+'-resume-journal.json')
            a=cli(task_file,journal,row['id']+'-paused',5);b=cli(task_file,journal,row['id']+'-resumed')
            c=cli(task_file,journal,row['id']+'-replayed') if b['status']=='completed' else dict(new_model_calls=-1,model_loaded=False,answers=[])
            ok=a['status']=='paused' and a['processed']==5 and b['reused_events']==5 and b['new_model_calls']==15 and correct(b,row) and b['entries']==original['entries'] and b['answers']==original['answers'] and b['tokens_consumed']==original['tokens_consumed'] and c['new_model_calls']==0 and not c['model_loaded'] and c['answers']==original['answers']
            meta['resume'].append(dict(id=row['id'],correct=ok,new_calls=b['new_model_calls'],replay_model_loaded=c['model_loaded']));save();print('RESUME',row['id'],ok,flush=True)
        # Prior heldout data is only a retention check; it never becomes training.
        old=ROOT/'data/direct-events-v1';old_manifest=json.loads((old/'manifest.json').read_text());assert file_digest(old/'heldout.json')==old_manifest['files']['heldout.json'];shutil.copy2(old/'heldout.json',run/'retention.json');meta['retention_sha256']=file_digest(old/'heldout.json')
        from tracker_runtime import Extractor
        model=Extractor();meta['model']=model.identity
        for row in json.loads((old/'heldout.json').read_text()):
            assert time.monotonic()-start<1200,'Phase time cap';model.reset(42)
            text=model(messages(row['sentence'],row['entities']))
            try:event=parse_event(text,row['entities'])
            except (ValueError,TypeError,KeyError):event=None
            meta['retention'].append(dict(id=row['id'],correct=event==row['event'],event=event,generations=model.generations));meta['retention_memory']=model.memory;save()
        meta.update(status='completed',passed=all(x['correct'] for k in ['fresh','resume','retention'] for x in meta[k]) and len(meta['retention'])==64);save();print('COMPLETE',meta['passed'],flush=True)
    except BaseException as exc:meta.update(status='failed',error=repr(exc));save();raise
if __name__=='__main__':main()
