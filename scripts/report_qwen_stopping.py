"""Verify saved runs/reviews and apply the predeclared concise-adapter gates."""
import argparse,json,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json

def load(arm,split):
 name='qwen-mlx-budget4096-thinking' if (arm,split)==('parent','regression') else (f'qwen-concise-parent-{split}' if arm=='parent' and split!='confirmation' else f'qwen-stopping-{arm}-{split}')
 record=ROOT/'docs/records'/f'{name}.json';r=json.loads(record.read_text())
 p=ROOT/'runs'/r['run']/'run.json';assert file_digest(p)==r['sha256']
 run=json.loads(p.read_text());assert run['status']=='completed'
 review=ROOT/'docs/records'/f'{name}-review.json';v=json.loads(review.read_text());assert v['source_sha256']==r['sha256']
 out={o['id']:o for o in run['outputs']};scores={o['id']:o for o in v['rows']};assert out.keys()==scores.keys()
 for k,o in out.items():o['semantic_correct']=scores[k]['correct'];o['review']=scores[k]
 return run,out,dict(record=str(record.relative_to(ROOT)),run_sha256=r['sha256'],review_sha256=file_digest(review))

def compare(p,a):
 assert p.keys()==a.keys()
 matched=[k for k in p if p[k]['semantic_correct'] and a[k]['semantic_correct']]
 pm=statistics.median(p[k]['tokens'] for k in matched) if matched else None
 am=statistics.median(a[k]['tokens'] for k in matched) if matched else None
 def stats(rows):
  return dict(correct=sum(o['semantic_correct'] for o in rows.values()),total=len(rows),strict_correct=sum(o['correct'] is True for o in rows.values()),truncated=sum(o['truncated'] for o in rows.values()),unfinished=sum(o['truncated'] or '</think>' not in o['text'] for o in rows.values()),median_tokens=statistics.median(o['tokens'] for o in rows.values()),total_generation_seconds=sum(o['seconds'] for o in rows.values()),by_family={f:sum(o['semantic_correct'] for o in rows.values() if o['family']==f) for f in sorted({o['family'] for o in rows.values()})})
 return dict(parent=stats(p),adapter=stats(a),matched_correct=len(matched),parent_matched_median_tokens=pm,adapter_matched_median_tokens=am,matched_median_token_reduction=1-am/pm if pm else None,fixes=[k for k in p if not p[k]['semantic_correct'] and a[k]['semantic_correct']],regressions=[k for k in p if p[k]['semantic_correct'] and not a[k]['semantic_correct']])

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['development','confirmation'],default='development');args=ap.parse_args()
 target=ROOT/f'docs/records/qwen-stopping-{args.phase}-decision.json';assert not target.exists()
 training=json.loads((ROOT/'docs/records/qwen-stopping-training-pilot.json').read_text());assert training['status']=='completed' and training['updates']==json.loads((ROOT/'docs/records/qwen-stopping-data.json').read_text())['max_updates'] and training['base_before']==training['base_after'] and training['adapter_before']!=training['adapter_after']
 assert file_digest(ROOT/training['adapter']/'adapters.safetensors')==training['adapter_sha256']
 result=dict(phase=args.phase,training_record_sha256=file_digest(ROOT/'docs/records/qwen-stopping-training-pilot.json'),adapter=training['adapter'],adapter_sha256=training['adapter_sha256'],evidence={},comparisons={})
 splits=['development','regression','retention'] if args.phase=='development' else ['confirmation']
 cache={};runs={};sample=['# Qwen verified-stopping '+args.phase+' samples','Single unblinded review; final answers scored independently of reasoning prose.']
 for split in splits:
  for arm in ['parent','adapter']:
   run,rows,ev=load(arm,split);cache[arm,split]=rows;runs[arm,split]=run;result['evidence'][arm+'-'+split]=ev
   if arm=='adapter':assert run['adapter_sha256']==training['adapter_sha256']
   if split!='retention':
    for o in rows.values():
     final=o['text'].rsplit('</think>',1)[-1] if '</think>' in o['text'] else '[No final answer; reasoning did not close.]'
     shown=final if len(final)<=1600 else final[:1000]+'\n[Repetitive middle omitted; full response preserved in run.json]\n'+final[-300:]
     sample.extend([f"\n## {arm} / {o['id']}",f"Correct: {o['semantic_correct']}; tokens: {o['tokens']}; truncated: {o['truncated']}",shown])
   else:
    for o in rows.values():sample.extend([f"\n## {arm} / {o['id']}",o['text'],o['review']['note']])
  assert runs['parent',split]['data_sha256']==runs['adapter',split]['data_sha256']
  assert runs['parent',split]['generation']==runs['adapter',split]['generation']
  if split!='retention':result['comparisons'][split]=compare(cache['parent',split],cache['adapter',split])
 if args.phase=='development':
  d=result['comparisons']['development'];r=result['comparisons']['regression'];p=cache['parent','retention'];a=cache['adapter','retention']
  result['retention']=dict(parent=sum(o['semantic_correct'] for o in p.values()),adapter=sum(o['semantic_correct'] for o in a.values()),template_leakage_ids=[k for k,o in a.items() if o['review']['template_leakage']])
  gates=dict(preserve_all_21=not r['regressions'],repair_two_of_three=len(r['fixes'])>=2,new_correctness_no_loss=d['adapter']['correct']>=d['parent']['correct'],family_loss_at_most_one=all(d['adapter']['by_family'][f]>=n-1 for f,n in d['parent']['by_family'].items()),matched_at_least_eight=d['matched_correct']>=8,token_reduction_at_least_40_percent=(d['matched_median_token_reduction'] or 0)>=.4,retention_loss_at_most_one=result['retention']['adapter']>=result['retention']['parent']-1,no_systematic_template_leakage=not result['retention']['template_leakage_ids'])
 else:
  dev=json.loads((ROOT/'docs/records/qwen-stopping-development-decision.json').read_text());assert dev['all_gates_pass'] and dev['adapter_sha256']==training['adapter_sha256']
  d=result['comparisons']['confirmation'];gates=dict(no_correctness_loss=d['adapter']['correct']>=d['parent']['correct'],token_reduction_at_least_40_percent=(d['matched_median_token_reduction'] or 0)>=.4,no_increase_unfinished=d['adapter']['unfinished']<=d['parent']['unfinished'])
 result['gates']=gates;result['all_gates_pass']=all(gates.values());result['decision']=('proceed_to_reserved_confirmation' if args.phase=='development' else 'keep_narrow_candidate') if result['all_gates_pass'] else 'reject_candidate_stop_branch'
 atomic_json(target,result);(ROOT/f'docs/QWEN_STOPPING_{args.phase.upper()}_SAMPLES.md').write_text('\n\n'.join(sample)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
