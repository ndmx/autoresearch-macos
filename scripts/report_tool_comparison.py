"""Summarize the frozen paired development comparison; preserve all failures."""
import json,sys,statistics
from pathlib import Path
from collections import Counter
from model_tools import ROOT
from tool_eval_tasks import correct
sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def main():
 dest=ROOT/'docs/records/tool-comparison-v1-results.json'
 if dest.exists():raise ValueError('Report exists; refuses overwrite')
 rec=json.loads((ROOT/'docs/records/tool-comparison-v1.json').read_text());run=ROOT/'runs'/rec['run'];assert file_digest(run/'run.json')==rec['sha256']
 r=json.loads((run/'run.json').read_text());assert r['status']=='completed' and len(r['outputs'])==140
 tasks={t['id']:t for t in json.loads((run/'tasks.json').read_text())}
 for o in r['outputs']:assert correct(tasks[o['id']],o['answer'])==o['correct']
 out={}
 for category in ['arithmetic','tracking','route']:
  baseline={o['id']:o for o in r['outputs'] if o['category']==category and o['arm']=='alone'}
  for arm in ['alone','tools']+(['checker'] if category=='route' else []):
   rows=[o for o in r['outputs'] if o['category']==category and o['arm']==arm];assert len(rows)==20
   fixes=sum(o['correct'] and not baseline[o['id']]['correct'] for o in rows);regressions=sum(not o['correct'] and baseline[o['id']]['correct'] for o in rows)
   rejected=[o for o in rows if o['rejection_seen']]
   summary=dict(correct=sum(o['correct'] for o in rows),total=20,fixes=fixes,regressions=regressions,calls=sum(o['calls'] for o in rows),invalid_calls=sum(o['invalid_calls'] for o in rows),selected_relevant=sum(o['selected_relevant'] for o in rows),successful_relevant=sum(o['successful_relevant'] for o in rows),statuses=dict(Counter(o['status'] for o in rows)),median_seconds=statistics.median(o['seconds'] for o in rows),median_tokens=statistics.median(o['tokens'] for o in rows),rejection_episodes=len(rejected),correct_after_rejection=sum(o['correct'] for o in rejected),correct_final_verified=sum(o['correct'] and o['final_route_verified'] for o in rows))
   summary['integration_gate']=arm!='alone' and summary['correct']>=18 and fixes-regressions>=2 and regressions<=1 and (arm!='checker' or summary['correct_final_verified']>=18)
   out[category+'-'+arm]=summary
 result=dict(run=rec['run'],run_sha256=rec['sha256'],report_source_sha256=file_digest(__file__),groups=out,seconds=r['seconds'],peak_memory={k:max(m[k] for m in r['memory']) for k in r['memory'][0]},limits='Nonthinking, narrow synthetic development tasks; not equal inference compute; no learning or general-intelligence claim.')
 atomic_json(dest,result);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
