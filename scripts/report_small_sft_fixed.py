"""Frozen final-set scoring with explicit separation of relative and absolute gates."""
import hashlib,json,re
from pathlib import Path
from report_smollm2_lora import score,digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def instruction_correct(row):
 if row['category']=='3':
  try:return json.loads(row['completion'])==json.loads(row['answer'])
  except (ValueError,TypeError):return False
 norm=lambda x:re.sub(r'\s+',' ',x.strip()).casefold()
 return norm(row['completion'])==norm(row['answer'])
def metric(rows):
 flags=[instruction_correct(r) if r['kind']=='instruction' else score(r)['semantic'] for r in rows];worlds={}
 for r,v in zip(rows,flags):
  if 'story_id' in r:worlds.setdefault(r['story_id'],[]).append(v)
 return dict(correct=sum(flags),total=len(rows),worlds_complete=sum(all(v) for v in worlds.values()),worlds=len(worlds))
def main():
 path=REC/'small-sft-fp32-evaluation.json';meta=json.loads(path.read_text());assert meta['status']=='completed';run=ROOT/'runs'/meta['run'];data=json.loads((run/'data.json').read_text());expected=data['test']+data['story_tests'];result={};lines=['# Small pretrained SFT: all final outputs',''];story=[]
 assert digest(run/'data.json')==meta['data_sha256'] and digest(run/'source.py')==meta['source_sha256']
 for label,v in meta['outputs'].items():
  assert digest(run/(label+'.json'))==v['sha256'] and v['weights_before']==v['weights_after'];rows=v['rows'];assert len(rows)==len(expected)
  for r,w in zip(rows,expected):assert all(r[k]==value for k,value in w.items())
  result[label]={kind:metric([r for r in rows if r['kind']==kind]) for kind in ['tracking','composition','instruction']}
  result[label]['slots']={str(i):metric([r for r in rows if r['kind']=='tracking' and r['slot']==i]) for i in [0,1]}
  for i,r in enumerate(rows):
   lines += [f'## {label} {i+1} ({r["kind"]})','',r['prompt'],'',r['completion'],'']
   if 'answer' in r:lines += ['Expected: '+r['answer'],'']
   else:story.append(dict(label=label,index=len([x for x in story if x['label']==label]),prompt=r['prompt'],completion=r['completion'],category=r['category']))
 parent,adapt=result['parent'],result['adapter'];gates=dict(tracking_gain=adapt['tracking']['correct']>=parent['tracking']['correct']+16,instruction_retention=adapt['instruction']['correct']>=parent['instruction']['correct']-2);quality={}
 review=REC/'small-sft-fp32-story-review.json'
 if review.exists():
  rv=json.loads(review.read_text());assert rv['evaluation_sha256']==digest(path)
  for label,ratings in rv['ratings'].items():
   assert len(ratings)==16 and all(all(r[k] in [0,1,2] for k in ['grammar','coherence','premise']) for r in ratings)
   quality[label]={k:sum(r[k] for r in ratings)/16 for k in ['grammar','coherence','premise']};quality[label]['full']=sum(r['coherence']==r['premise']==2 for r in ratings)
  a,b=quality['parent'],quality['adapter'];gates['story_retention']=b['full']>=a['full']-2 and all(b[k]>=a[k]-.25 for k in ['grammar','coherence','premise'])
 decision=dict(run=meta['run'],selected_step=meta['selected_step'],scores=result,quality=quality,gates=gates,relative_gates_pass=bool(quality) and all(gates.values()),absolute_story_gate=bool(quality) and quality['adapter']['full']>=12,review_status='completed' if quality else 'pending',evaluation_sha256=digest(path),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'),source_sha256=digest(Path(__file__)))
 (REC/'small-sft-fp32-decision.json').write_text(json.dumps(decision,indent=2)+'\n');(REC/'small-sft-fp32-story-outputs.json').write_text(json.dumps(story,indent=2)+'\n');(ROOT/'docs/SMALL_SFT_FP32_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(decision,indent=2))
if __name__=='__main__':main()
