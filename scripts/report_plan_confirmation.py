"""Verify prior-training provenance and new frozen evaluations; no new training."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
REC=ROOT/'docs/records'
def main():
 data=json.loads((REC/'plan-confirmation-data.json').read_text());review=json.loads((REC/'plan-confirmation-review.json').read_text());tr=json.loads((REC/'plan-sft-seed42-pilot.json').read_text());assert tr['status']=='completed' and tr['base_before']==tr['base_after'] and tr['adapter_before']!=tr['adapter_after']
 run=ROOT/'runs'/tr['run'];assert file_digest(run/'adapter/adapter_model.safetensors')==tr['adapter_file_sha256']
 for f,k in [('source.py','source_sha256'),('data.json','data_sha256'),('protocol.md','protocol_sha256')]:assert file_digest(run/f)==tr[k]
 scores={};resources={};lines=['# Plan SFT: all80 generations reviewed',''];cases=data['evaluation']+data['retention']
 for arm in ['parent','adapter']:
  p=REC/f'plan-confirmation-{arm}-evaluation.json';v=json.loads(p.read_text());assert v['status']=='completed' and file_digest(p)==review['evaluation_sha256'][arm] and v['data_sha256']==file_digest(REC/'plan-confirmation-data.json')
  run=ROOT/'runs'/v['run'];assert file_digest(run/'outputs.json')==v['outputs_sha256'] and v['weights_before']==v['weights_after']
  for f,h in v['artifact_sha256'].items():assert file_digest(run/f)==h
  if arm=='adapter':assert v['adapter_sha256']==tr['adapter_file_sha256']
  ratings=review['ratings'][arm];assert len(ratings)==len(v['rows'])==40
  for row,out,g in zip(cases,v['rows'],ratings):
   assert row['id']==out['id']==g['id'] and type(g['pass']) is bool
   lines += [f'## {arm}: {row["id"]}','',row['prompt'],'','Output: '+out['completion'],'',f'Pass: {g["pass"]}. '+g['note'],'']
  scores[arm]=dict(full_plan=sum(g['pass'] for g in ratings[:32]),prose=sum(g['pass'] for g in ratings[32:]),canonical_guard=sum(x['delivery']['source']=='model' for x in v['rows'][:32]),both_branches=sum(ratings[i]['pass'] and ratings[i+1]['pass'] for i in range(0,32,2)),by_wording={k:sum(g['pass'] for row,g in zip(cases[:32],ratings[:32]) if row['split_condition']==k) for k in ['fresh_changed_wording']})
  scores[arm]['by_family']={f:sum(g['pass'] for row,g in zip(cases[:32],ratings[:32]) if row['family']==f) for f in ['supply','location','ownership','tools']}
  resources[arm]=dict(seconds=v['seconds'],peak_driver_gib=max(m['driver'] for m in v['memory'])/2**30,max_swap_growth_mib=max(m['swap']-v['swap_before'] for m in v['memory'])/2**20,truncated=sum(x['hit_token_limit'] for x in v['rows']))
 a,b=scores['parent'],scores['adapter'];before=review['ratings']['parent'][:32];after=review['ratings']['adapter'][:32];result=dict(new_training=False,evaluation_weights_unchanged=True,repaired=sum(not x['pass'] and y['pass'] for x,y in zip(before,after)),regressed=sum(x['pass'] and not y['pass'] for x,y in zip(before,after)),scores=scores,passes_gate=b['full_plan']>=24 and b['full_plan']>=a['full_plan']+8 and b['prose']>=a['prose']-1,base_unchanged=True,adapter_changed=True,training=dict(run=tr['run'],steps=tr['steps'],seconds=tr['seconds'],peak_driver_gib=max(m['driver'] for m in tr['memory'])/2**30,max_swap_growth_mib=max(m['swap']['bytes']-tr['swap_before']['bytes'] for m in tr['memory'])/2**20,adapter_sha256=tr['adapter_file_sha256']),evaluation_resources=resources,review_sha256=file_digest(REC/'plan-confirmation-review.json'),evaluation_sha256=review['evaluation_sha256'])
 atomic_json(REC/'plan-confirmation-decision.json',result);(ROOT/'docs/PLAN_SFT_CONFIRMATION_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
