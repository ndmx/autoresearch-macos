"""Matched invariance scores, not counterfactual-change scores."""
import argparse,json
from pathlib import Path
from report_smollm2_lora import score,digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def aggregate(rows):
 scored=[(r,score(r)) for r in rows];objects={};worlds={}
 for r,s in scored:objects.setdefault(r['case_id'],[]).append(s['semantic']);worlds.setdefault(r['group'],[]).append(s['semantic'])
 return dict(correct=sum(s['semantic'] for r,s in scored),total=len(rows),exact=sum(s['exact'] for r,s in scored),format_valid=sum(s['format_valid'] for r,s in scored),objects_correct=sum(all(x) for x in objects.values()),objects_total=len(objects),worlds_correct=sum(all(x) for x in worlds.values()),worlds_total=len(worlds),by_task={t:dict(correct=sum(s['semantic'] for r,s in scored if r['task']==t),total=sum(r['task']==t for r in rows)) for t in ['location','holder']})
def comparison(base,changed):
 key=lambda r:(r['group'],r['object'],r['task'])
 a={key(r):r for r in base};b={key(r):r for r in changed};assert a.keys()==b.keys();assert all(a[k]['answer']==b[k]['answer'] for k in a)
 before=aggregate(base);after=aggregate(changed)
 return dict(correct_to_wrong=sum(score(a[k])['semantic'] and not score(b[k])['semantic'] for k in a),wrong_to_correct=sum(not score(a[k])['semantic'] and score(b[k])['semantic'] for k in a),candidate_changes=sum(score(a[k])['candidates']!=score(b[k])['candidates'] for k in a),questions=len(a),accuracy_delta=after['correct']-before['correct'],fragility_flag=after['correct']<=before['correct']-3)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['order','length','objects'],required=True);stage=ap.parse_args().stage
 m=json.loads((REC/f'smollm2-stress-{stage}.json').read_text());assert m['status']=='completed';run=ROOT/'runs'/m['run']
 assert digest(run/'data.json')==m['data_sha256'] and digest(run/'source.py')==m['source_sha256']
 pack=json.loads((run/'data.json').read_text());expected=[r for c in pack['stages'][stage] for r in c['rows']];result={};lines=[f'# Frozen stress check: {stage}','']
 for seed,s in m['seeds'].items():
  assert s['weights_before']==s['weights_after'] and digest(run/f'seed{seed}.json')==s['outputs_sha256'];rows=s['outputs'];assert len(rows)==len(expected)
  for r,w in zip(rows,expected):assert all(r[k]==v for k,v in w.items())
  conditions=list(dict.fromkeys(r['condition'] for r in rows));allgroups={c:[r for r in rows if r['condition']==c] for c in conditions};primary={c:[r for r in allgroups[c] if r['primary']] for c in conditions}
  result[seed]=dict(primary={c:aggregate(primary[c]) for c in conditions},all_objects={c:aggregate(allgroups[c]) for c in conditions},comparisons={c:comparison(primary[conditions[0]],primary[c]) for c in conditions[1:]})
  if stage=='objects':result[seed]['all_object_interleaving']=comparison(allgroups['two_grouped'],allgroups['two_interleaved'])
  if stage=='length':
   prior=json.loads((REC/'smollm2-stress-order.json').read_text())['seeds'][seed]['outputs'];old={r['prompt']:r for r in prior if r['condition']=='baseline'}
   assert all(r['token_ids']==old[r['prompt']]['token_ids'] for r in allgroups['4']);result[seed]['four_event_baseline_reproduced']=True
  for i,r in enumerate(rows):lines += [f'## Seed{seed}, {r["condition"]}, question{i+1}','',r['prompt'],'',f'Expected: {r["answer"]}','','Output: '+r['completion'],'',f'Score: {score(r)}','']
 decision=dict(stage=stage,run=m['run'],seeds=result,raw_sha256=digest(REC/f'smollm2-stress-{stage}.json'),report_sha256=digest(Path(__file__)),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'))
 (REC/f'smollm2-stress-{stage}-decision.json').write_text(json.dumps(decision,indent=2)+'\n');(ROOT/f'docs/SMOLLM2_STRESS_{stage.upper()}_SAMPLES.md').write_text('\n'.join(lines))
 for seed,r in result.items():print(stage,seed,'PRIMARY',r['primary'],'COMPARISONS',r['comparisons']);print('ALL OBJECTS',r['all_objects'])
if __name__=='__main__':main()
