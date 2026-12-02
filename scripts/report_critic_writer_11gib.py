"""Verify and report swap-stopped11GiB retry; never score absent revisions."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
REC=ROOT/'docs/records'
def main():
 p=REC/'critic-writer-11gib-critic.json';v=json.loads(p.read_text());review=json.loads((REC/'critic-writer-11gib-review.json').read_text())
 assert v['status']=='failed' and review['evaluation_sha256']==file_digest(p)
 run=ROOT/'runs'/v['run'];assert json.loads((run/'outputs.json').read_text())==v['rows'] and json.loads((run/'run.json').read_text())==v
 for f,h in v['artifact_sha256'].items():assert file_digest(run/f)==h
 for dep,h in v['dependency_sha256'].items():assert dep=='draft' and file_digest(REC/'critic-writer-cache-draft.json')==h
 draft=json.loads((REC/'critic-writer-cache-draft.json').read_text());assert draft['status']=='completed' and draft['weights_before']==draft['weights_after']==v['weights_before']
 assert file_digest(ROOT/'runs'/draft['run']/'outputs.json')==draft['outputs_sha256']
 for f,h in draft['artifact_sha256'].items():assert file_digest(ROOT/'runs'/draft['run']/f)==h
 old=json.loads((REC/'critic-writer-cache-critic.json').read_text());assert all(a['messages']==b['messages'] and a['completion']==b['completion'] for a,b in zip(old['rows'],v['rows']))
 assert len(v['rows'])==len(review['ratings'])==5 and not (REC/'critic-writer-11gib-revision.json').exists()
 lines=['#11GiB retry: all five critic outputs reviewed',''];cases=json.loads((REC/'critic-writer-data.json').read_text())['cases']
 for case,a,b,g in zip(cases,draft['rows'],v['rows'],review['ratings']):
  assert case['id']==a['id']==b['id']==g['id'];lines += [f'## {case["id"]}','',case['story'],'','Verified plan: '+json.dumps(case['verified_plan']),'','Draft: '+a['completion'],'','Critic: '+b['completion'],'',g['note'],'']
 peak=max(m['driver'] for m in v['memory'])/2**30;growth=max(m['swap']-v['swap_before'] for m in v['memory'])/2**20
 assert peak<11 and growth>128
 result=dict(status='swap_stopped',driver_cap_gib=11,peak_driver_gib=peak,peak_rss_gib=max(m['rss'] for m in v['memory'])/2**30,swap_before_mib=v['swap_before']/2**20,max_swap_growth_mib=growth,critic_reviews=5,correct_approvals=4,false_approvals=1,revisions=0,efficacy_conclusion=None,advance_pipeline=False,evaluation_sha256=file_digest(p),review_sha256=file_digest(REC/'critic-writer-11gib-review.json'),first_three_critics_reproduced=True,post_failure_weight_hash_available=False)
 atomic_json(REC/'critic-writer-11gib-decision.json',result);(ROOT/'docs/CRITIC_WRITER_11GIB_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
