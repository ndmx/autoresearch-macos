"""Verify partial experiment evidence without treating resource failure as a score."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
REC=ROOT/'docs/records'
def main():
 review=json.loads((REC/'critic-writer-review.json').read_text());ev={};resources={}
 for label in ['draft','cache-draft','cache-critic']:
  p=REC/f'critic-writer-{label}.json';v=json.loads(p.read_text());ev[label]=v;assert file_digest(p)==review['evaluation_sha256'][label]
  run=ROOT/'runs'/v['run']
  for f,h in v['artifact_sha256'].items():assert file_digest(run/f)==h
  assert json.loads((run/'run.json').read_text())==v
  for dep,h in v['dependency_sha256'].items():assert file_digest(REC/f'critic-writer-cache-{dep}.json')==h
  if v['status']=='completed':assert v['weights_before']==v['weights_after'] and file_digest(run/'outputs.json')==v['outputs_sha256']
  resources[label]=dict(status=v['status'],generated=len(v['rows']),peak_driver_gib=max(m['driver'] for m in v['memory'])/2**30,peak_rss_gib=max(m['rss'] for m in v['memory'])/2**30,max_swap_growth_mib=max(m['swap']-v['swap_before'] for m in v['memory'])/2**20)
 assert ev['draft']['status']=='failed' and ev['cache-draft']['status']=='completed' and ev['cache-critic']['status']=='failed'
 assert not (REC/'critic-writer-cache-revision.json').exists()
 assert all(a['completion']==b['completion'] for a,b in zip(ev['draft']['rows'],ev['cache-draft']['rows']))
 grades=review['ratings']['draft'];assert len(grades)==16 and len(review['critic'])==3
 scores={k:sum(x[k] for x in grades) for k in ['state_correct','readable','plan_compliant']}
 cases=json.loads((REC/'critic-writer-data.json').read_text())['cases'];lines=['# Resource-stopped critic experiment: all generated text reviewed','', 'The first12 original drafts match recovery drafts exactly. No revision was generated.','']
 for i,(case,out,g) in enumerate(zip(cases,ev['cache-draft']['rows'],grades)):
  assert case['id']==out['id']==g['id'];lines += [f'## {case["id"]}','',case['story'],'','Plan: '+json.dumps(case['verified_plan']),'','Draft: '+out['completion'],'',g['note'],'']
  if i<3:
   c=ev['cache-critic']['rows'][i];cr=review['critic'][i];assert c['id']==cr['id']==case['id'];lines += ['Critic: '+c['completion'],'',cr['note'],'']
 result=dict(status='resource_stopped',draft_scores=scores,critic_reviews_completed=3,correct_approvals=3,revisions_completed=0,efficacy_conclusion=None,advance_pipeline=False,reason='Critic exceeded6GiB driver cap after bounded cache recovery; no revision or efficacy comparison.',resources=resources,evaluation_sha256=review['evaluation_sha256'],review_sha256=file_digest(REC/'critic-writer-review.json'),initial12_drafts_reproduced=True,completed_draft_weights_unchanged=True,failed_stages_post_weight_hash_available=False)
 atomic_json(REC/'critic-writer-decision.json',result);(ROOT/'docs/CRITIC_WRITER_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
