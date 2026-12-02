"""Verify frozen outputs and apply preregistered repair gates."""
import json
from pathlib import Path
from report_small_sft_fixed import metric
from report_smollm2_lora import digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def main():
 path=REC/'small-prose-repair-evaluation.json';ev=json.loads(path.read_text());assert ev['status']=='completed';run=ROOT/'runs'/ev['run'];data=json.loads((run/'data.json').read_text());assert digest(run/'data.json')==ev['data_sha256'] and digest(run/'source.py')==ev['source_sha256'];scores={};stories={};lines=['# Prose repair: frozen outputs','']
 for label,v in ev['outputs'].items():
  assert digest(run/(label+'.json'))==v['sha256'] and v['weights_before']==v['weights_after'];expected=data['story_tests'] if label=='parent' else data['test']+data['story_tests'];assert len(v['rows'])==len(expected)
  for r,w in zip(v['rows'],expected):assert all(r[k]==x for k,x in w.items())
  scores[label]={kind:metric([r for r in v['rows'] if r['kind']==kind]) for kind in ['tracking','instruction','composition']};stories[label]=[r for r in v['rows'] if r['kind']=='story_generation']
  for r in v['rows']:lines += [f'## {label}: {r.get("id", r["kind"])}','',r['prompt'],'',r['completion'],'']
 quality={};gates={};review=REC/'small-prose-repair-story-review.json'
 if review.exists():
  rv=json.loads(review.read_text());assert rv['evaluation_sha256']==digest(path)
  for label in ['parent','starting','repair']:
   ratings=rv['ratings'][label];assert len(ratings)==16
   for i,r in enumerate(ratings):assert r['id']==stories[label][i]['id'] and all(r[k] in [0,1,2] for k in ['grammar','coherence','premise'])
   quality[label]={k:sum(r[k] for r in ratings)/16 for k in ['grammar','coherence','premise']};quality[label]['full']=sum(r['coherence']==r['premise']==2 for r in ratings)
  a,b,p=quality['starting'],quality['repair'],quality['parent'];gates=dict(prose_gain=b['full']>=a['full']+4,parent_prose_retention=b['full']>=p['full'],prose_means_retained=all(b[k]>=a[k] for k in ['grammar','coherence','premise']),tracking_retention=scores['repair']['tracking']['correct']>=scores['starting']['tracking']['correct']-4,instruction_retention=scores['repair']['instruction']['correct']>=scores['starting']['instruction']['correct']-2)
 decision=dict(scores=scores,quality=quality,gates=gates,relative_gates_pass=bool(gates) and all(gates.values()),absolute_story_gate=bool(quality) and quality['repair']['full']>=12,evaluation_sha256=digest(path),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'),source_sha256=digest(Path(__file__)),review_status='completed' if quality else 'pending')
 (REC/'small-prose-repair-decision.json').write_text(json.dumps(decision,indent=2)+'\n');(REC/'small-prose-repair-story-outputs.json').write_text(json.dumps(stories,indent=2)+'\n');(ROOT/'docs/SMALL_PROSE_REPAIR_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(decision,indent=2))
if __name__=='__main__':main()
