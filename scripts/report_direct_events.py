"""Verify frozen evidence and report the predeclared direct-event adoption gate."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def report():
 data=ROOT/'data/direct-events-v1';manifest=json.loads((data/'manifest.json').read_text())
 assert file_digest(ROOT/'docs/DIRECT_EVENTS_PROTOCOL.md')==manifest['protocol_sha256']
 for f,h in manifest['files'].items():assert file_digest(data/f)==h
 result=dict(protocol_sha256=manifest['protocol_sha256'],phases={},comparisons={})
 all_runs=[]
 def load(arm,split):
  rec=json.loads((ROOT/f'docs/records/direct-events-{arm}-{split}.json').read_text());p=ROOT/'runs'/rec['run']/'run.json';assert file_digest(p)==rec['sha256'];r=json.loads(p.read_text());assert r['status']=='completed'
  rows=json.loads((data/(split+'.json')).read_text());assert [x['id'] for x in r['outputs']]==[x['id'] for x in rows]
  assert r['data_sha256']==manifest['files'][split+'.json'] and r['protocol_sha256']==manifest['protocol_sha256']
  assert r['source_sha256']==file_digest(p.parent/'run_direct_event_eval.py')
  for helper in ['direct_events.py','native_final.py']:assert file_digest(p.parent/helper)==file_digest(ROOT/'scripts'/helper)
  for o,row in zip(r['outputs'],rows):
   if split in ['heldout','development']:assert o['correct']==(o.get('event')==row['event'])
   elif split=='stories':assert o['correct']==(o.get('answer')==row['expected']);assert o['all_events_correct']==(o['applied_events']==row['events']);assert o['applied_events']==row['events'][:len(o['applied_events'])]
   elif 'expected' in row:assert o['correct']==(o.get('answer','').strip()==row['expected'])
  assert rec['correct']==sum(x.get('correct') is True for x in r['outputs'])
  result['phases'][arm+'-'+split]=dict(run=r['run'],sha256=rec['sha256'],correct=rec['correct'],total=len(rows),seconds=r['seconds'],tokens=sum(x['tokens'] for x in r['outputs']))
  all_runs.append(r);return r['outputs']
 load('parent','development')
 for split in ['heldout','stories','regression']:
  p=load('parent',split);a=load('adapter',split)
  fixes=[x['id'] for x,y in zip(p,a) if x.get('correct') is False and y.get('correct') is True]
  regressions=[x['id'] for x,y in zip(p,a) if x.get('correct') is True and y.get('correct') is False]
  result['comparisons'][split]=dict(fixes=fixes,regressions=regressions,net_fixes=len(fixes)-len(regressions))
  if split=='stories':
   for arm,rows in [('parent',p),('adapter',a)]:
    result['phases'][arm+'-'+split]['exact_sequences']=sum(x['all_events_correct'] for x in rows)
    result['phases'][arm+'-'+split]['correct_applied_events']=sum(len(x['applied_events']) for x in rows)
    result['phases'][arm+'-'+split]['stops']={s:sum(x['status']==s for x in rows) for s in sorted({x['status'] for x in rows})}
 review=json.loads((ROOT/'docs/records/direct-events-prose-review.json').read_text())
 for arm in ['parent','adapter']:assert review[arm+'_run_sha256']==result['phases'][arm+'-regression']['sha256']
 t=json.loads((ROOT/'docs/records/direct-events-training-pilot.json').read_text());assert t['status']=='completed' and t['base_before']==t['base_after'] and t['adapter_before']!=t['adapter_after'];assert t['data_sha256']==manifest['files']['train.json'];assert file_digest(ROOT/t['adapter']/'adapters.safetensors')==t['adapter_sha256'];assert t['source_sha256']==file_digest(ROOT/'runs'/t['run']/'train_direct_events.py')
 for r in all_runs:
  if r['arm']=='adapter':assert r['adapter_sha256']==t['adapter_sha256']
 h=result['comparisons']['heldout'];gates=dict(exact_events=result['phases']['adapter-heldout']['correct']>=60,net_fixes=h['net_fixes']>=2,event_regressions=len(h['regressions'])<=1,exact_stories=result['phases']['adapter-stories']['exact_sequences']>=18,preservation=not result['comparisons']['regression']['regressions'],prose=review['no_obvious_degradation'])
 result.update(gates=gates,decision='keep candidate for controlled grammar' if all(gates.values()) else 'reject adapter',training=dict(run=t['run'],updates=t['updates'],examples=t['examples'],seconds=t['seconds'],trainable_parameters=t['trainable_parameters'],adapter=t['adapter'],adapter_sha256=t['adapter_sha256'],base_unchanged=True,adapter_changed=True))
 result['resources']=dict(training_peak_gib=max(x['peak_active_gib'] for x in t['memory']),evaluation_peak_gib=max(x['active_gib'] for r in all_runs for x in r['memory']),max_rss_gib=max([x['rss_gib'] for x in t['memory']]+[x['rss_gib'] for r in all_runs for x in r['memory']]),max_swap_growth_mib=max([x['swap_growth_mib'] for x in t['memory']]+[x['swap_growth_mib'] for r in all_runs for x in r['memory']]))
 out=ROOT/'docs/records/direct-events-results.json';assert not out.exists();atomic_json(out,result);print(json.dumps(result,indent=2))
if __name__=='__main__':report()
