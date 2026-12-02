"""Verify system-only comparison and select the measured runtime default."""
import json
from pathlib import Path
from report_smollm2_lora import digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def main():
 p=REC/'writer-prompt-evaluation.json';ev=json.loads(p.read_text());assert ev['status']=='completed';run=ROOT/'runs'/ev['run']
 for f,k in [('source.py','source_sha256'),('data.json','data_sha256'),('protocol.md','protocol_sha256'),('prompts.py','prompts_sha256'),('engine.py','engine_sha256')]:assert digest(run/f)==ev[k]
 old=json.loads((REC/'tracker-writer-evaluation.json').read_text());assert old['adapter_sha256']==ev['adapter_sha256'];review=json.loads((REC/'writer-prompt-review.json').read_text());assert review['evaluation_sha256']==digest(p);scores={};lines=['# System prompt comparison','']
 for a,b,c in zip(old['outputs']['guided']['rows'],ev['outputs']['legacy']['rows'],ev['outputs']['explicit']['rows']):assert a['completion']==b['completion'] and a['prompt_used']==b['prompt_used']==c['prompt_used'] and a['id']==b['id']==c['id']
 for label in ['legacy','explicit']:
  v=ev['outputs'][label];assert v['weights_before']==v['weights_after'] and digest(run/(label+'.json'))==v['sha256'];ratings=review['ratings'][label];assert len(ratings)==len(v['rows'])==16
  for r,out in zip(ratings,v['rows']):
   assert r['id']==out['id'] and all(type(r[k]) is bool for k in ['state_correct','readable','plan_compliant'])
   lines += [f'## {label}: {out["id"]}','',out['completion'],'',r['note'],'']
  scores[label]={k:sum(r[k] for r in ratings) for k in ['state_correct','readable','plan_compliant']};scores[label]['guard_accepted']=sum(r['delivery']['source']=='model' for r in v['rows'])
 a,b=scores['legacy'],scores['explicit'];adopt=b['state_correct']>=a['state_correct']+2 and b['readable']>=a['readable'] and b['plan_compliant']>=a['plan_compliant'];result=dict(scores=scores,adopt_explicit=adopt,default='explicit' if adopt else 'legacy',evaluation_sha256=digest(p),review_sha256=digest(REC/'writer-prompt-review.json'),legacy_reproduced=True,user_messages_identical=True,weights_unchanged=True,source_sha256=digest(Path(__file__)))
 (REC/'writer-prompt-decision.json').write_text(json.dumps(result,indent=2)+'\n');(REC/'writer-prompt-policy.json').write_text(json.dumps(dict(default=result['default'],status='comparison_completed',decision_sha256=digest(REC/'writer-prompt-decision.json'),scope='latest paired2400 tracked writer'),indent=2)+'\n');(ROOT/'docs/WRITER_SYSTEM_PROMPT_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
