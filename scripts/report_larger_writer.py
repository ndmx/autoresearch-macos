"""Verify preserved comparison evidence and apply predeclared candidate gates."""
import json
from pathlib import Path
from report_smollm2_lora import digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def main():
 review=json.loads((REC/'larger-writer-review.json').read_text());scores={};evaluations={};lines=['# Larger writer: all raw outputs reviewed','']
 for label in ['small','large']:
  p=REC/f'larger-writer-{label}-evaluation.json';ev=json.loads(p.read_text());evaluations[label]=ev
  assert ev['status']=='completed' and digest(p)==review['evaluation_sha256'][label]
  run=ROOT/'runs'/ev['run']
  for f,k in [('source.py','source_sha256'),('data.json','data_sha256'),('protocol.md','protocol_sha256'),('prompts.py','prompts_sha256'),('engine.py','engine_sha256')]:assert digest(run/f)==ev[k]
  v=ev['outputs'][label];assert v['weights_before']==v['weights_after'] and digest(run/(label+'.json'))==v['sha256']
  ratings=review['ratings'][label];assert len(ratings)==len(v['rows'])==16
  for r,out in zip(ratings,v['rows']):
   assert r['id']==out['id'] and all(type(r[k]) is bool for k in ['state_correct','readable','plan_compliant'])
   lines += [f'## {label}: {out["id"]}','',out['story'],'','Plan: '+json.dumps(out['verified_plan']),'','Raw output:','',out['completion'],'',r['note'],'',f'State/readable/plan: {r["state_correct"]}/{r["readable"]}/{r["plan_compliant"]}','']
  scores[label]={k:sum(r[k] for r in ratings) for k in ['state_correct','readable','plan_compliant']};scores[label]['guard_accepted']=sum(r['delivery']['source']=='model' for r in v['rows'])
  scores[label]['peak_driver_gib']=max(m['driver'] for m in ev['memory'])/2**30;scores[label]['peak_rss_gib']=max(m['rss'] for m in ev['memory'])/2**30;scores[label]['max_swap_growth_mib']=max(m['swap']-ev['swap_before'] for m in ev['memory'])/2**20
 for a,b in zip(evaluations['small']['outputs']['small']['rows'],evaluations['large']['outputs']['large']['rows']):assert a['id']==b['id'] and a['prompt_used']==b['prompt_used'] and a['system_prompt']==b['system_prompt']
 a,b=scores['small'],scores['large'];advance=b['state_correct']>=12 and b['state_correct']>=a['state_correct']+4 and b['readable']>=a['readable'] and b['plan_compliant']>=12 and b['plan_compliant']>=a['plan_compliant']
 result=dict(scores=scores,advance_larger_writer=advance,evaluation_sha256=review['evaluation_sha256'],review_sha256=digest(REC/'larger-writer-review.json'),messages_identical=True,weights_unchanged=True,source_sha256=digest(Path(__file__)))
 (REC/'larger-writer-decision.json').write_text(json.dumps(result,indent=2)+'\n');(ROOT/'docs/LARGER_WRITER_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
