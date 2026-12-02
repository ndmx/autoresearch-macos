"""Apply frozen step3 gates and export all three checkpoint controls."""
import json
from pathlib import Path
from report_smollm2_lora import summarize,digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
TARGET={'own_revisit','recipient_revisit','new_retriever','two_object_redrop'}
def main():
 m=json.loads((REC/'smollm2-continuation-verification.json').read_text());assert m['status']=='completed';run=ROOT/'runs'/m['run']
 assert digest(run/'source.py')==m['source_sha256'] and digest(run/'confirmation.json')==m['confirmation_sha256']
 for file,h in m['outputs_sha256'].items():assert digest(run/file)==h
 cases=json.loads((run/'confirmation.json').read_text())['questions'];diagnostic=json.loads((REC/'smollm2-fit-summary.json').read_text())
 decisions={};allrows={};lines=['# Continuation confirmation: all checkpoint outputs','']
 for seed in [42,43]:
  modes={};rows={}
  for kind in ['original','revised','continued']:
   data=json.loads((run/f'seed{seed}-{kind}-fresh.json').read_text());assert len(data)==len(cases)
   for actual,want in zip(data,cases):assert all(actual[k]==v for k,v in want.items())
   rows[kind]=data;modes[kind]={group:summarize([r for r in data if group=='all' or (r['category'] in TARGET)==(group=='targeted')]) for group in ['all','original','targeted']}
  before=modes['revised'];after=modes['continued'];orig=modes['original']
  gates=dict(targeted_answers=after['targeted']['semantic']>=before['targeted']['semantic']+4,targeted_pairs=after['targeted']['complete_pairs']>=before['targeted']['complete_pairs']+2,original_answers=after['original']['semantic']>=before['original']['semantic']-2,original_pairs=after['original']['complete_pairs']>=before['original']['complete_pairs']-1,beats_original_total=after['all']['semantic']>=orig['all']['semantic'])
  train=json.loads((run/f'seed{seed}-continued-train.json').read_text());ts=summarize(train);ts.pop('scored');ts['token_nll']=sum(x['nll']*x['target_tokens'] for x in train)/sum(x['target_tokens'] for x in train)
  retention=json.loads((run/f'seed{seed}-continued-retention.json').read_text());record=dict(groups=modes,gates=gates,tracking_gate=all(gates.values()),targeted_train_before=diagnostic['groups'][str(seed)]['train']['targeted'],targeted_train_after=ts,retention_status='pending')
  review=REC/f'smollm2-continued-seed{seed}-review.json'
  if review.exists():
   rv=json.loads(review.read_text());assert rv['verification_run']==m['run'] and rv['output_sha256']==digest(run/f'seed{seed}-continued-retention.json')
   rating=rv['ratings'];assert len(rating)==8 and all(all(x[k] in [0,1,2] for k in ['grammar','coherence','premise']) for x in rating)
   agg={**{k:sum(x[k] for x in rating)/8 for k in ['grammar','coherence','premise']},'full':sum(x['coherence']==x['premise']==2 for x in rating)}
   prev=json.loads((REC/f'smollm2-lora-mix-seed{seed}-decision.json').read_text())['retention']['revised'];passed=agg['full']>=prev['full']-1 and all(agg[k]>=prev[k]-.25 for k in ['grammar','coherence','premise'])
   record.update(retention_status='completed',retention_before=prev,retention_after=agg,retention_gate=passed,all_gates_pass=all(gates.values()) and passed,review_sha256=digest(review))
  decisions[str(seed)]=record;allrows[str(seed)]=dict(fresh=rows,targeted_train=train,retention=retention)
  for i in range(len(cases)):
   lines += [f'## Seed{seed}, question{i+1}','',cases[i]['prompt'],'',f"Expected: {cases[i]['answer']}"]
   for kind in rows:lines += ['',f"**{kind}:** {rows[kind][i]['completion']}"]
   lines += ['']
  for i,r in enumerate(retention):lines += [f'## Seed{seed}, retention{i+1}','',r['prompt'],'',r['completion'],'']
 decision=dict(verification_run=m['run'],seeds=decisions,confirmed=all(x.get('all_gates_pass',False) for x in decisions.values()),report_sha256=digest(Path(__file__)),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'),verification_sha256=digest(REC/'smollm2-continuation-verification.json'))
 (REC/'smollm2-continuation-decision.json').write_text(json.dumps(decision,indent=2)+'\n');(REC/'smollm2-continuation-outputs.json').write_text(json.dumps(dict(run=m['run'],seeds=allrows),indent=2)+'\n');(ROOT/'docs/SMOLLM2_CONTINUATION_SAMPLES.md').write_text('\n'.join(lines))
 print('CONFIRMED',decision['confirmed'])
 for seed,r in decisions.items():
  print('SEED',seed,'GATES',r['gates'],'RETENTION',r.get('retention_after'),r.get('retention_gate'))
  for mode,groups in r['groups'].items():print(mode,{g:(s['semantic'],s['total'],s['complete_pairs']) for g,s in groups.items()})
  print('TRAIN',r['targeted_train_before']['semantic'],r['targeted_train_after']['semantic'])
if __name__=='__main__':main()
