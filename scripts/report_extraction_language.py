"""Verify matched language experiment artifacts and recompute hybrid scores."""
import argparse,json,sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
import extraction_language as lang
import curated_tracking as ct
from entity_tracker import EntityTracker
from scripts.run_curated_tracking import read_rows


def verify(path):
 meta=json.loads((path/'run.json').read_text());result=json.loads((path/'result.json').read_text())
 if meta['status']!='completed' or result['config']['smoke']:raise ValueError('Full completed run required')
 for n,h in {**meta['files_sha256'],**meta['outputs_sha256']}.items():
  if file_digest(path/n)!=h:raise ValueError('Snapshot changed: '+n)
 for n in ('extraction_language.py','scripts/run_extraction_language.py','curated_tracking.py','entity_tracker.py'):
  if file_digest(ROOT/n)!=file_digest(path/n):raise ValueError('Reporter source drift')
 baseline=ROOT/'runs'/meta['baseline'];bm=json.loads((baseline/'run.json').read_text())
 if file_digest(baseline/'run.json')!=meta['baseline_run_sha256']:raise ValueError('Baseline metadata differs')
 for n,h in {**bm['files_sha256'],**bm['outputs_sha256']}.items():
  if file_digest(baseline/n)!=h:raise ValueError('Baseline source changed')
 for n,h in bm['files_sha256'].items():
  if n!='config.json' and not n.startswith('data/') and file_digest(path/n)!=h:raise ValueError('Inherited source differs: '+n)
 if file_digest(path/'baseline.pt')!=file_digest(baseline/'training_checkpoint.pt'):raise ValueError('Baseline weights differ')
 if file_digest(path/'tracker.pt')!=file_digest(baseline/'tracker.pt'):raise ValueError('Tracker weights differ')
 pack={s:read_rows(path/'data'/(s+'.jsonl')) for s in ('train','dev')}
 if pack!=lang.build():raise ValueError('Dataset not reproducible')
 lang.audit(pack)
 saved=torch.load(path/'training_checkpoint.pt',weights_only=True)
 if saved['steps']!=result['steps'] or saved['batch_state']['batches_seen']!=result['steps']:raise ValueError('Update mismatch')
 if {int(s['step']) for s in saved['optimizer_state_dict']['state'].values()}!={result['steps']}:raise ValueError('Adam counters differ')
 before=torch.load(path/'baseline.pt',weights_only=True)
 oldresult=json.loads((baseline/'result.json').read_text())
 if saved['model_config']!=before['model_config'] or result['parameters']!=oldresult['parameters']:raise ValueError('Architecture differs')
 if result['steps']!=oldresult['steps'] or result['supervised_tokens']!=oldresult['supervised_tokens']:raise ValueError('Unmatched training budget')
 if saved['supervised_tokens']!=result['supervised_tokens']:raise ValueError('Target token mismatch')
 del saved,before
 frozen=torch.load(path/'tracker.pt',weights_only=True);tracker=EntityTracker(**frozen['model_config']);tracker.load_state_dict(frozen['model_state_dict'])
 results={};extract={}
 for label,group,pred_file,detail_file in [('baseline',pack['dev'],'baseline_predictions.json','baseline_details.json'),
  ('new',pack['dev'],'predictions.json','details.json'),('train',pack['train'],'train_predictions.json','train_details.json')]:
  detail=json.loads((path/detail_file).read_text());pred=json.loads((path/pred_file).read_text())
  replay,hist,fail=ct.hybrid_rollout(tracker,group,detail['extracted'])
  if replay!=pred or hist!=detail['histories'] or fail!=detail['failures']:raise ValueError('Hybrid replay differs')
  for cat,stats in detail['extraction'].items():
   sub=group if cat=='overall' else [r for r in group if r['category']==cat];items=ct.extraction_items(sub)
   if stats['events']!=len(items) or stats['exact']!=sum(detail['extracted'][t['id']]==t['target'] for t in items):raise ValueError('Extraction metrics differ')
   if stats['invalid_stories']!=sum(r['id'] in fail for r in sub):raise ValueError('Invalid count differs')
   whole=sum(len(hist[r['id']])==len(r['events']) and all(t['state']==s for t,s in zip(hist[r['id']],r['states'])) for r in sub)
   if stats['all_states_correct']!=whole:raise ValueError('State score differs')
   for a,v in stats['by_action'].items():
    action=[t for t in items if t['target'].split()[0]==a]
    if v!=dict(count=len(action),correct=sum(detail['extracted'][t['id']]==t['target'] for t in action)):raise ValueError('Action score differs')
  oracle={t['id']:t['target'] for t in ct.extraction_items(group)}
  ceiling,_,_=ct.hybrid_rollout(tracker,group,oracle)
  if ct.score(group,ceiling)!=detail['oracle_scores']:raise ValueError('Oracle differs')
  selected=group if label=='train' else [r for r in group if not r['category'].startswith('old_')]
  results[label]=ct.score(selected,{r['id']:pred[r['id']] for r in selected});extract[label]=detail['extraction']
  if label=='baseline':
   old=json.loads((baseline/'predictions.json').read_text())
   if {k:pred[k] for k in old}!=old:raise ValueError('Old baseline outputs differ')
  if label=='new' and ct.score(group,pred)!=result['scores']:raise ValueError('All-dev scores differ')
 if results['new']!=result['primary_scores'] or results['baseline']!=result['baseline_primary_scores'] or results['train']!=result['training_scores']:raise ValueError('Primary scores differ')
 gates={c:s['accuracy']>=.95 and s['pair_accuracy']>=.9 for c,s in results['new'].items() if c!='overall'}
 if gates!=result['primary_gates']:raise ValueError('Gates differ')
 posthoc={}
 for label in ('baseline','new'):
  categories=[results[label][c] for c in ('syntax','lexical','both_new')]
  count=sum(c['count'] for c in categories);correct=sum(c['correct'] for c in categories)
  pairs=sum(c['pairs'] for c in categories);both=sum(c['both_correct'] for c in categories)
  posthoc[label]=dict(count=count,correct=correct,accuracy=correct/count,pairs=pairs,both_correct=both,pair_accuracy=both/pairs)
 memory=result['memory']
 baseline_memory=json.loads((path/'baseline_evaluation.json').read_text())['memory']
 return dict(run=path.name,baseline=baseline.name,seed=result['config']['seed'],steps=result['steps'],
  target_tokens=result['supervised_tokens'],training_seconds=result['training_seconds'],scores=results,extraction=extract,
  posthoc_unseen_language_only=posthoc,
  delta=results['new']['overall']['accuracy']-results['baseline']['overall']['accuracy'],
  passed=all(gates.values()) and results['train']['overall']['accuracy']>=.95,
  old_diagnostics={c:s for c,s in result['scores'].items() if c.startswith('old_')},
  driver_peak_sampled_bytes=max(m[k]['driver_bytes'] for m in memory+baseline_memory for k in ('before','after')),end_memory=memory[-1]['after'])


def main():
 p=argparse.ArgumentParser();p.add_argument('runs',nargs=2,type=Path);a=p.parse_args()
 rows=[verify(r.resolve()) for r in a.runs]
 if {r['seed'] for r in rows}!={42,43}:raise ValueError('Both seeds required')
 report=dict(runs=rows,improvement_gate=all(r['delta']>=.05 for r in rows),reliability_gate=all(r['passed'] for r in rows),
  final_test_read=False,verification='Source/data/output and baseline hashes, dataset reproduction, fixed targets and update budget, Adam counts, own-state hybrid replay and all saved scores.',
  limitation='No full GPT regeneration in reporter; workers reload-check four examples. Finite authored grammar, not arbitrary-language evaluation.')
 atomic_json(ROOT/'docs/records/extraction-language-result.json',report)
 for r in rows:print(json.dumps({k:r[k] for k in ('run','seed','scores','delta','passed')},indent=2))

if __name__=='__main__':main()
