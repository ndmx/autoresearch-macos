"""One frozen twelve-execution scale evaluation, with no retries."""
import json,shutil,sys,time
from pathlib import Path
from datetime import datetime,timezone
from model_tools import ROOT
from tracker_service import run_story
from tracker_runtime import Extractor
from run_support import atomic_json,file_digest

def main():
    data=ROOT/'data/tracker-expansion-v1';manifest=json.loads((data/'manifest.json').read_text())
    assert file_digest(ROOT/'docs/TRACKER_EXPANSION_PROTOCOL.md')==manifest['protocol_sha256']
    assert file_digest(data/'scale.json')==manifest['files']['scale.json']
    record=ROOT/'docs/records/tracker-expansion-scale.json';assert not record.exists()
    run=ROOT/'runs'/('tracker-scale-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
    sources=[ROOT/'scripts'/n for n in ['tracker_service.py','tracker_runtime.py','tracker_expansion_data.py','run_tracker_scale.py','direct_events.py','native_final.py']]+[ROOT/'lessons/mini_world.py',ROOT/'docs/TRACKER_EXPANSION_PROTOCOL.md',data/'manifest.json',data/'scale.json']
    for p in sources:shutil.copy2(p,run/p.name)
    meta=dict(status='running',run=run.name,source_hashes={p.name:file_digest(p) for p in sources},outputs=[]);start=time.monotonic();engine=None
    def save():
        meta['seconds']=time.monotonic()-start
        if engine:meta['memory']=engine.memory
        atomic_json(run/'run.json',meta);atomic_json(record,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),correct=sum(x['correct'] for x in meta['outputs']),total=len(meta['outputs'])))
    save()
    try:
        engine=Extractor();meta['model']=engine.identity
        for row in json.loads((data/'scale.json').read_text()):
            for seed in manifest['seeds']:
                engine.reset(seed);t=time.monotonic();result=run_story(row['task'],engine)
                applied=[x['event'] for x in result['entries']];assert applied==row['events'][:len(applied)],'Wrong event applied'
                correct=result['status']=='completed' and applied==row['events'] and result['snapshot']==row['expected']
                meta['outputs'].append(dict(id=row['id'],seed=seed,correct=correct,result=result,generations=engine.generations,tokens=engine.tokens,seconds=time.monotonic()-t));save();print(row['id'],seed,result['status'],correct,engine.tokens,flush=True)
        meta['status']='completed';meta['passed']=sum(x['correct'] for x in meta['outputs'])>=11;save()
    except BaseException as exc:meta.update(status='failed',error=repr(exc));save();raise
if __name__=='__main__':main()
