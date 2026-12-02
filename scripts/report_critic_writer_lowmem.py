"""Verify lower-memory inference and reviewed repair outcomes."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
REC=ROOT/'docs/records'
def main():
 review=json.loads((REC/'critic-writer-lowmem-review.json').read_text());ev={};resources={};scores={}
 for stage in ['draft','critic','revision']:
  p=REC/('critic-writer-cache-draft.json' if stage=='draft' else f'critic-writer-lowmem-{stage}.json');v=json.loads(p.read_text());ev[stage]=v;assert v['status']=='completed' and file_digest(p)==review['evaluation_sha256'][stage]
  run=ROOT/'runs'/v['run'];assert file_digest(run/'outputs.json')==v['outputs_sha256'] and v['weights_before']==v['weights_after']
  for f,h in v['artifact_sha256'].items():assert file_digest(run/f)==h
  for dep,h in v['dependency_sha256'].items():assert file_digest(REC/('critic-writer-cache-draft.json' if dep=='draft' else f'critic-writer-lowmem-{dep}.json'))==h
  assert len(v['rows'])==16
  resources[stage]=dict(seconds=v['seconds'],generation_seconds=sum(x['seconds'] for x in v['rows']),peak_driver_gib=max(m['driver'] for m in v['memory'])/2**30,peak_rss_gib=max(m['rss'] for m in v['memory'])/2**30,max_swap_growth_mib=max(m['swap']-v['swap_before'] for m in v['memory'])/2**20,truncated=sum(x['hit_token_limit'] for x in v['rows']))
  if stage!='critic':
   ratings=review['ratings'][stage];assert len(ratings)==16
   for a,b in zip(ratings,v['rows']):assert a['id']==b['id'] and all(type(a[k]) is bool for k in ['state_correct','readable','plan_compliant'])
   scores[stage]={k:sum(x[k] for x in ratings) for k in ['state_correct','readable','plan_compliant']};scores[stage]['guard_accepted']=sum(x['delivery']['source']=='model' for x in v['rows'])
 assert len({v['weights_before'] for v in ev.values()})==1
 old=json.loads((REC/'critic-writer-11gib-critic.json').read_text());reproduced=all(a['messages']==b['messages'] and a['token_ids']==b['token_ids'] for a,b in zip(old['rows'],ev['critic']['rows']));assert reproduced
 lines=['# Lower-memory critic: all48 outputs reviewed',''];cases=json.loads((REC/'critic-writer-data.json').read_text())['cases']
 assert len(review['critic'])==16
 for i,case in enumerate(cases):
  lines += [f'## {case["id"]}','',case['story'],'','Plan: '+json.dumps(case['verified_plan']),'']
  for stage in ['draft','critic','revision']:
   out=ev[stage]['rows'][i];g=review['critic'][i] if stage=='critic' else review['ratings'][stage][i];assert out['id']==g['id']==case['id'];lines += [f'### {stage}','',out['completion'],'',g['note'],'']
 a,b=review['ratings']['draft'],review['ratings']['revision'];fixed=sum(not x['plan_compliant'] and y['plan_compliant'] for x,y in zip(a,b));damaged=sum(x['plan_compliant'] and not y['plan_compliant'] for x,y in zip(a,b));s,t=scores['draft'],scores['revision']
 result=dict(scores=scores,plan_failures_repaired=fixed,plan_successes_damaged=damaged,advance_pipeline=t['plan_compliant']>=12 and t['plan_compliant']>=s['plan_compliant']+4 and t['state_correct']>=s['state_correct'] and t['readable']>=s['readable'] and damaged<=1,critic_valid_issues=sum(x['valid_issue'] for x in review['critic']),critic_false_accusations=sum(x['false_accusation'] for x in review['critic']),resources=resources,weights_unchanged=True,prior_five_critics_reproduced=reproduced,evaluation_sha256=review['evaluation_sha256'],review_sha256=file_digest(REC/'critic-writer-lowmem-review.json'))
 atomic_json(REC/'critic-writer-lowmem-decision.json',result);(ROOT/'docs/CRITIC_WRITER_LOWMEM_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
