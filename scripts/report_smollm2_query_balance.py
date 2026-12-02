"""Score frozen query-role arms with unchanged answer scoring."""
import json
from pathlib import Path
from report_smollm2_lora import score,digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def stats(rows):
 scored=[score(r) for r in rows];worlds={}
 for r,s in zip(rows,scored):worlds.setdefault(r['story_id'],[]).append(s['semantic'])
 return dict(correct=sum(s['semantic'] for s in scored),total=len(rows),exact=sum(s['exact'] for s in scored),format_valid=sum(s['format_valid'] for s in scored),complete_worlds=sum(all(v) for v in worlds.values()),worlds=len(worlds))
def main():
 p=REC/'smollm2-query-evaluation.json';meta=json.loads(p.read_text());assert meta['status']=='completed';run=ROOT/'runs'/meta['run'];data=json.loads((run/'data.json').read_text())
 assert digest(run/'data.json')==meta['data_sha256'] and digest(run/'source.py')==meta['source_sha256']
 result={};samples=['# Query-balance outputs',''];ret=[]
 for label,v in meta['seeds'].items():
  assert v['weights_before']==v['weights_after'] and digest(run/(label+'.json'))==v['outputs_sha256'];rows=v['outputs'];result[label]={}
  for split in ['evaluation','composition','fit']:
   subset=[r for r in rows if r['split']==split];assert len(subset)==len(data[split])
   for r,w in zip(subset,data[split]):assert all(r[k]==val for k,val in w.items())
   result[label][split]={'all':stats(subset),**{f'slot{i}':stats([r for r in subset if r['slot']==i]) for i in [0,1]},**{t:stats([r for r in subset if r['task']==t]) for t in ['holder','location']}}
  for i,r in enumerate(rows):
   samples += [f'## {label} question {i+1} ({r["split"]})','',r['prompt'],'',r['completion'],'']
   if r['split']=='retention':ret.append(dict(label=label,index=len([x for x in ret if x['label']==label]),prompt=r['prompt'],completion=r['completion']))
   else:samples += [f'Expected: {r["answer"]}; correct: {score(r)["semantic"]}','']
 gates={}
 for seed in [42,43]:
  start,first,bal=[result[f'seed{seed}-{a}'] for a in ['starting','first','balanced']]
  gates[str(seed)]=dict(second_slot_gain=bal['evaluation']['slot1']['correct']>=first['evaluation']['slot1']['correct']+8,first_slot_vs_control=bal['evaluation']['slot0']['correct']>=first['evaluation']['slot0']['correct']-4,first_slot_vs_start=bal['evaluation']['slot0']['correct']>=start['evaluation']['slot0']['correct']-4,composition=bal['composition']['all']['correct']>=first['composition']['all']['correct']-2)
 review=REC/'smollm2-query-retention-review.json';retention={}
 if review.exists():
  rv=json.loads(review.read_text());assert rv['evaluation_sha256']==digest(p)
  for label,ratings in rv['ratings'].items():
   assert len(ratings)==8 and all(all(r[k] in [0,1,2] for k in ['grammar','coherence','premise']) for r in ratings)
   retention[label]={k:sum(r[k] for r in ratings)/8 for k in ['grammar','coherence','premise']};retention[label]['full']=sum(r['coherence']==r['premise']==2 for r in ratings)
  for seed in [42,43]:
   a,b=retention[f'seed{seed}-starting'],retention[f'seed{seed}-balanced'];gates[str(seed)]['retention']=b['full']>=a['full']-1 and all(b[k]>=a[k]-.25 for k in ['grammar','coherence','premise'])
 result=dict(evaluation_run=meta['run'],evaluation_sha256=digest(p),scores=result,gates=gates,retention=retention,retention_status='completed' if retention else 'pending',confirmed=bool(retention) and all(all(g.values()) for g in gates.values()),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'),source_sha256=digest(Path(__file__)))
 (REC/'smollm2-query-decision.json').write_text(json.dumps(result,indent=2)+'\n');(REC/'smollm2-query-retention-outputs.json').write_text(json.dumps(ret,indent=2)+'\n');(ROOT/'docs/SMOLLM2_QUERY_SAMPLES.md').write_text('\n'.join(samples))
 print(json.dumps({k:result[k] for k in ['gates','confirmed']},indent=2))
 for label,s in result['scores'].items():print(label,{split:{k:v['correct'] for k,v in scores.items()} for split,scores in s.items()})
if __name__=='__main__':main()
