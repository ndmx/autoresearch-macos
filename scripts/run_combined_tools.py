"""Paired tool-use and preservation evaluation; no evaluation feedback training."""
import argparse,json,shutil,time
from datetime import datetime,timezone
from model_tools import ROOT
from run_support import atomic_json,file_digest
from tool_learning import BoundTools,run_loop
from combined_runtime import SwitchingExtractor
from combined_tools import run_combined
from tracker_service import GenerationError,parse_event
from direct_events import messages

def score(row,result):
    trace=result['trace'];category=row['category'];completed=result['status']=='completed'
    if category=='clarify':
        c=result.get('clarify',{});correct=completed and not trace and c.get('field')==row['expected'] and '?' in c.get('question','')
    else:correct=completed and result.get('answer','').strip()==row['expected']
    if category=='no_tool':correct=correct and not trace
    return dict(correct=bool(correct),first_request_exact=(bool(trace) and trace[0]['action']==row['request']) if 'request' in row else None,tool_calls=len(trace),tool_errors=sum(not t['result']['ok'] for t in trace),unnecessary_calls=len(trace) if category in ('clarify','no_tool') else 0)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--arm',choices=['baseline','trained','combined'],required=True);a=ap.parse_args()
    data=ROOT/'data/combined-tools-v1';manifest=json.loads((data/'manifest.json').read_text());assert manifest['protocol_sha256']==file_digest(ROOT/'docs/COMBINED_TOOLS_PROTOCOL.md')
    for n,h in manifest['files'].items():assert file_digest(data/n)==h
    record=ROOT/f'docs/records/combined-tools-{a.arm}.json';assert not record.exists()
    run=ROOT/'runs'/('combined-tools-'+a.arm+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
    sources=[ROOT/'scripts'/n for n in ['run_combined_tools.py','combined_tools.py','combined_runtime.py','combined_tools_data.py','tool_learning.py','tool_learning_runtime.py','tracker_runtime.py','tracker_history.py','tracker_service.py','tracker_journal.py','direct_events.py','model_tools.py','native_final.py']]+[ROOT/'docs/COMBINED_TOOLS_PROTOCOL.md',data/'manifest.json']
    for f in sources:shutil.copy2(f,run/f.name)
    shutil.copytree(data/'fixtures',run/'fixtures')
    meta=dict(status='running',arm=a.arm,run=run.name,sources={f.name:file_digest(f) for f in sources},outputs=[],data_hashes=manifest['files']);start=time.monotonic();engine=None
    def save():
        meta['seconds']=time.monotonic()-start
        if engine:meta['memory']=engine.memory;meta['switches']=engine.switches
        atomic_json(run/'run.json',meta);atomic_json(record,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),counts={s:dict(correct=sum(x.get('correct') is True for x in meta['outputs'] if x['split']==s),total=sum(x['split']==s for x in meta['outputs'])) for s in ['eval','retention','regression']}))
    save()
    try:
        engine=SwitchingExtractor();meta['models']=dict(engine.identities);meta['model']=dict(engine.identity)
        for split in ['eval','retention','regression']:
            rows=json.loads((data/(split+'.json')).read_text());shutil.copy2(data/(split+'.json'),run/(split+'.json'))
            for row in rows:
                engine.reset(42);t=time.monotonic();result={}
                try:
                    if split=='eval':
                        tools=BoundTools(row.get('task'),ROOT/row['journal'] if row.get('journal') else None)
                        if a.arm=='combined':
                            result=run_combined(row['question'],row.get('context'),lambda msgs:engine.generate('baseline',msgs),lambda msgs:engine.generate('trained',msgs),tools)
                            routing=result.get('routing') or {};category=row['category']
                            result['route_correct']=(routing.get('route')==category if category in ('calculator','history') else ('answer' in routing if category=='no_tool' else routing.get('clarify',{}).get('field')==row['expected']))
                        else:result=run_loop(row['question'],row.get('context'),lambda msgs:engine.generate(a.arm,msgs),tools)
                        result.update(score(row,result));result['category']=row['category']
                    elif split=='retention':
                        text=engine.generate('trained' if a.arm=='trained' else 'baseline',messages(row['sentence'],row['entities']));result=dict(status='completed',text=text)
                        try:result['correct']=parse_event(text,row['entities'])==row['event']
                        except (ValueError,TypeError,KeyError) as exc:result.update(status='invalid_event',correct=False,error=str(exc))
                    else:
                        answer=engine.generate('trained' if a.arm=='trained' else 'baseline',[dict(role='user',content=row['prompt'])]);result=dict(status='completed',answer=answer,correct=answer.strip()==row['expected'] if 'expected' in row else None)
                except GenerationError as exc:result=dict(status='generation_failed',error=str(exc),correct=False)
                result.update(id=row['id'],split=split,generations=engine.generations,tokens=engine.tokens,seconds=time.monotonic()-t);meta['outputs'].append(result);save()
                if split!='retention' or len(meta['outputs'])%16==0:print(a.arm,split,row['id'],result['status'],result.get('correct'),flush=True)
        meta['status']='completed';save();print('COMPLETE',run,flush=True)
    except BaseException as exc:meta.update(status='failed',error=repr(exc));save();raise
if __name__=='__main__':main()
