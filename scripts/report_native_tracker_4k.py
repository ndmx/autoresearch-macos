"""Verify and summarize the paired full-story native-mode pilot."""
import json,statistics,sys
from collections import Counter,defaultdict
from pathlib import Path
from model_tools import ROOT
sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def selected_events(output):
    events=[]
    for item in output['trace']:
        if 'event' in item:events.append(item['event'])
        elif item.get('kind')=='tool' and item['response']['ok'] and item['request']['arguments'].get('action')=='apply':events.extend(item['request']['arguments']['events'])
    return events

def main():
 dest=ROOT/'docs/records/native-tracker-4k-v1-results.json'
 if dest.exists():raise ValueError('Report exists; no overwrite')
 rec=json.loads((ROOT/'docs/records/native-tracker-4k-v1.json').read_text());run=ROOT/'runs'/rec['run'];assert file_digest(run/'run.json')==rec['sha256']
 r=json.loads((run/'run.json').read_text());assert r['status']=='completed' and len(r['outputs'])==20
 cases={x['id']:x for x in json.loads((run/'tasks.json').read_text())};groups={}
 for arm in ['guided_think']:
  rows=[o for o in r['outputs'] if o['arm']==arm];assert len(rows)==20
  actions=defaultdict(lambda:dict(expected=0,processed=0,correct=0));selected_count=0
  for o in rows:
   expected=cases[o['id']]['events'];events=selected_events(o);selected_count+=len(events)
   assert o['correct']==(o['answer']==cases[o['id']]['expected'])
   assert o['event_correct']==sum(a==b for a,b in zip(events,expected))
   assert o['all_events_correct']==(events==expected)
   for i,e in enumerate(expected):
    actions[e['action']]['expected']+=1
    if i<len(events):actions[e['action']]['processed']+=1;actions[e['action']]['correct']+=events[i]==e
  groups[arm]=dict(correct=sum(o['correct'] for o in rows),total=20,all_events_correct=sum(o['all_events_correct'] for o in rows),event_correct=sum(o['event_correct'] for o in rows),events_processed=selected_count,events_expected=sum(o['event_total'] for o in rows),by_action=dict(actions),statuses=dict(Counter(o['status'] for o in rows)),median_tokens=statistics.median(o['tokens'] for o in rows),median_seconds=statistics.median(o['seconds'] for o in rows),total_tokens=sum(o['tokens'] for o in rows))
 g=groups['guided_think']
 result=dict(run=rec['run'],run_sha256=rec['sha256'],report_source_sha256=file_digest(__file__),groups=groups,gate_passed=g['correct']>=18 and g['all_events_correct']>=18,seconds=r['seconds'],peak_memory={k:max(m[k] for m in r['memory']) for k in r['memory'][0]})
 mismatch_fields=Counter();mismatches=[];abstentions=[]
 for o in r['outputs']:
  for step,(got,want) in enumerate(zip(selected_events(o),cases[o['id']]['events'])):
   if got!=want:
    fields=[k for k in ['action','subject','target'] if got[k]!=want[k]]
    mismatch_fields.update(fields);mismatches.append(dict(id=o['id'],step=step,expected=want,selected=got,fields=fields,final_correct=o['correct']))
  if o['status']=='no_matching_event':
   entry=o['trace'][-1];abstentions.append(dict(id=o['id'],step=entry['step'],intended_event_available=cases[o['id']]['events'][entry['step']] in entry['choices']))
 result.update(mismatch_fields=dict(mismatch_fields),mismatches=mismatches,abstentions=abstentions)
 atomic_json(dest,result);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
