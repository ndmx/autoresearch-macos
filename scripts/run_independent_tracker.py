"""Frozen independent comparisons: no combined decoder/training arm."""
import argparse,json,shutil,time
from datetime import datetime,timezone
from model_tools import ROOT
from run_support import atomic_json,file_digest
from independent_runtime import IndependentExtractor
from tracker_service import parse_event,run_story,GenerationError
from direct_events import messages


def main():
    p=argparse.ArgumentParser();p.add_argument('--arm',choices=['baseline','constrained','copy'],required=True);p.add_argument('--compatibility-fix',action='store_true');a=p.parse_args()
    suffix='-compatibility' if a.compatibility_fix else ''
    assert not a.compatibility_fix or a.arm=='constrained'
    data=ROOT/'data/independent-tracker-v1';manifest=json.loads((data/'manifest.json').read_text());assert file_digest(ROOT/'docs/INDEPENDENT_TRACKER_PROTOCOL.md')==manifest['protocol_sha256']
    for n,h in manifest['files'].items():assert file_digest(data/n)==h
    record=ROOT/f'docs/records/independent-tracker-{a.arm}{suffix}.json';assert not record.exists()
    run=ROOT/'runs'/('independent-tracker-'+a.arm+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
    sources=[ROOT/'scripts'/n for n in ['run_independent_tracker.py','independent_runtime.py','entity_constraints.py','tracker_runtime.py','tracker_service.py','direct_events.py','native_final.py']]+[ROOT/'docs/INDEPENDENT_TRACKER_PROTOCOL.md',data/'manifest.json']
    for f in sources:shutil.copy2(f,run/f.name)
    meta=dict(status='running',arm=a.arm,compatibility_fix=a.compatibility_fix,run=run.name,sources={f.name:file_digest(f) for f in sources},outputs=[],data_hashes=manifest['files']);start=time.monotonic();engine=None
    def save():
        meta['seconds']=time.monotonic()-start
        if engine:meta['memory']=engine.memory
        atomic_json(run/'run.json',meta);atomic_json(record,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),counts={s:dict(correct=sum(x.get('correct') is True for x in meta['outputs'] if x['split']==s),total=sum(x['split']==s for x in meta['outputs'])) for s in ['fresh','retention','stories','regression']}))
    save()
    try:
        engine=IndependentExtractor(a.arm);meta['model']=engine.identity
        for split in ['fresh','retention','stories','regression']:
            rows=json.loads((data/(split+'.json')).read_text());shutil.copy2(data/(split+'.json'),run/(split+'.json'))
            for row in rows:
                engine.reset(42);t=time.monotonic();result=dict(status='invalid_event',correct=False)
                try:
                    if split=='stories':
                        result=run_story(row['task'],engine);events=[x['event'] for x in result['entries']];assert events==row['events'][:len(events)]
                        result['correct']=result['status']=='completed' and events==row['events'] and result['snapshot']==row['expected']
                    elif split=='regression':
                        answer=engine([dict(role='user',content=row['prompt'])]);result=dict(status='completed',answer=answer,correct=answer.strip()==row['expected'] if 'expected' in row else None)
                    else:
                        text=engine(messages(row['sentence'],row['entities']));result['text']=text
                        try:
                            event=parse_event(text,row['entities']);result.update(status='completed',event=event,correct=event==row['event'])
                        except (ValueError,TypeError,KeyError) as exc:result['error']=str(exc)
                except GenerationError as exc:result=dict(status='generation_failed',error=str(exc),correct=False)
                result.update(id=row['id'],split=split,generations=engine.generations,tokens=engine.tokens,seconds=time.monotonic()-t);meta['outputs'].append(result);save()
                if result.get('correct') is False or len(meta['outputs'])%16==0 or split in ('stories','regression'):print(a.arm,split,row['id'],result['status'],result.get('correct'),flush=True)
        meta['status']='completed';save();print('COMPLETE',run,flush=True)
    except BaseException as exc:meta.update(status='failed',error=repr(exc));save();raise
if __name__=='__main__':main()
