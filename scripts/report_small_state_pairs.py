"""Verified retention scoring; pair success requires reviewed free-text branches."""
import json,re
from pathlib import Path
from report_small_sft_fixed import metric
from report_smollm2_lora import digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def pair_metrics(rows,ratings):
 assert len(rows)==len(ratings) and len({r['id'] for r in rows})==len(rows)
 groups={}
 for r,v in zip(rows,ratings):
  assert r['id']==v['id'] and type(v['state_correct']) is bool
  groups.setdefault(r['pair_id'],[]).append((r,v))
 result=dict(branches_correct=sum(v['state_correct'] for v in ratings),branches=len(rows),pairs_correct=0,pairs=len(groups),families={},identical_pairs=0)
 for items in groups.values():
  assert len(items)==2 and {r['branch'] for r,v in items}=={0,1};family=items[0][0]['family'];assert items[1][0]['family']==family
  norm=lambda text:re.sub(r'\s+',' ',text.strip()).casefold()
  identical=norm(items[0][0]['completion'])==norm(items[1][0]['completion']);passed=all(v['state_correct'] for r,v in items) and not identical
  result['pairs_correct']+=passed;result['identical_pairs']+=identical;f=result['families'].setdefault(family,dict(correct=0,total=0));f['correct']+=passed;f['total']+=1
 return result

def main():
 path=REC/'small-state-pairs-evaluation.json';ev=json.loads(path.read_text());assert ev['status']=='completed';run=ROOT/'runs'/ev['run'];data=json.loads((run/'data.json').read_text());assert digest(run/'data.json')==ev['data_sha256'] and digest(run/'source.py')==ev['source_sha256'];scores={};generations={};lines=['# Paired state training: all evaluation outputs','']
 expected=data['test']+data['story_tests']+data['paired_tests']
 for label,v in ev['outputs'].items():
  assert digest(run/(label+'.json'))==v['sha256'] and v['weights_before']==v['weights_after'];assert len(v['rows'])==len(expected)
  for r,w in zip(v['rows'],expected):assert all(r[k]==x for k,x in w.items())
  scores[label]={kind:metric([r for r in v['rows'] if r['kind']==kind]) for kind in ['tracking','instruction','composition']}
  generations[label]={kind:[r for r in v['rows'] if r['kind']==kind] for kind in ['story_generation','paired_generation']}
  for r in v['rows']:lines += [f'## {label}: {r.get("id",r["kind"])}','',r['prompt'],'',r['completion'],'']
 quality={};pairs={};gates={};rp=REC/'small-state-pairs-generation-review.json'
 if rp.exists():
  review=json.loads(rp.read_text());assert review['evaluation_sha256']==digest(path)
  for label in ['starting','repair']:
   ratings=review['prose'][label];assert len(ratings)==24
   for row,v in zip(generations[label]['story_generation'],ratings):assert row['id']==v['id'] and all(v[k] in [0,1,2] for k in ['grammar','coherence','premise'])
   quality[label]={k:sum(v[k] for v in ratings)/24 for k in ['grammar','coherence','premise']};quality[label]['full']=sum(v['coherence']==v['premise']==2 for v in ratings)
   assert len(review['pairs'][label])==48;pairs[label]=pair_metrics(generations[label]['paired_generation'],review['pairs'][label])
  a,b=quality['starting'],quality['repair'];gates=dict(pair_minimum=pairs['repair']['pairs_correct']>=16,pair_gain=pairs['repair']['pairs_correct']>=pairs['starting']['pairs_correct']+8,prose_retention=b['full']>=a['full']-2 and all(b[k]>=a[k]-.25 for k in ['grammar','coherence','premise']),tracking_retention=scores['repair']['tracking']['correct']>=scores['starting']['tracking']['correct']-4,instruction_retention=scores['repair']['instruction']['correct']>=scores['starting']['instruction']['correct']-2)
 decision=dict(scores=scores,quality=quality,pairs=pairs,gates=gates,gates_pass=bool(gates) and all(gates.values()),review_status='completed' if gates else 'pending',evaluation_sha256=digest(path),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'),source_sha256=digest(Path(__file__)))
 (REC/'small-state-pairs-decision.json').write_text(json.dumps(decision,indent=2)+'\n');(REC/'small-state-pairs-generations.json').write_text(json.dumps(generations,indent=2)+'\n');(ROOT/'docs/SMALL_STATE_PAIRS_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(decision,indent=2))
if __name__=='__main__':main()
