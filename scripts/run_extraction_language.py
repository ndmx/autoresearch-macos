"""Matched fresh language-curriculum runs with frozen baseline evaluation."""
import argparse,json,shutil,sys,uuid
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
import extraction_language as lang
import curated_tracking as ct
from scripts import run_curated_tracking as legacy
BASELINES={42:'curated-tracking-20260925T134647Z-d9a8a7',43:'curated-tracking-20260925T135157Z-1d1977'}


def prepare():
 pack=lang.build();audit=lang.audit(pack);path=ROOT/'data/extraction-language-v1'
 if path.exists():
  manifest=json.loads((path/'manifest.json').read_text())
  for n,h in manifest['files_sha256'].items():
   if file_digest(path/n)!=h:raise ValueError('Pack changed')
  for split,rows in pack.items():
   if legacy.read_rows(path/(split+'.jsonl'))!=rows:raise ValueError('Pack not reproducible')
  return path
 path.mkdir(parents=True)
 for split,rows in pack.items():(path/(split+'.jsonl')).write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
 shutil.copy2(ROOT/'data/curated-tracking-v1/original.jsonl',path/'original.jsonl')
 atomic_json(path/'manifest.json',dict(audit=audit,templates=dict(train=lang.TRAIN,syntax=lang.SYNTAX,lexical=lang.LEXICAL,both=lang.BOTH),
  source_train_sha256=file_digest(ROOT/'data/curated-tracking-v1/train.jsonl'),
  generator_sha256=file_digest(ROOT/'extraction_language.py'),
  files_sha256={p.name:file_digest(p) for p in path.glob('*.jsonl')},final_test_read=False))
 return path


def evaluate(model,rows,tokenizer,memory,label):
 """Same hybrid mechanics, with inference input construction independent of gold."""
 from scripts.train_tracking_trace import predict
 import torch
 items=lang.observations(rows);unique={}
 for t in items:unique.setdefault(t['prompt'],t)
 selected=list(unique.values())
 encoded=[dict(id=t['id'],prompt=tokenizer.encode(t['prompt'],prepend=tokenizer.get_bos_token_id())) for t in selected]
 raw=predict(model,encoded,tokenizer,20,memory,label)
 by_prompt={t['prompt']:raw[t['id']] for t in selected}
 extracted={t['id']:by_prompt[t['prompt']] for t in items}
 tracker=legacy.load_tracker();before={k:v.clone() for k,v in tracker.state_dict().items()}
 answers,histories,failures=ct.hybrid_rollout(tracker,rows,extracted)
 if any(not torch.equal(before[k],v) for k,v in tracker.state_dict().items()):raise ValueError('Tracker changed')
 stats={}
 for category in ['overall']+sorted({r['category'] for r in rows}):
  group=rows if category=='overall' else [r for r in rows if r['category']==category]
  events=ct.extraction_items(group)
  stats[category]=dict(events=len(events),exact=sum(extracted[t['id']]==t['target'] for t in events),
   invalid_stories=sum(r['id'] in failures for r in group),
   all_states_correct=sum(len(histories[r['id']])==len(r['events']) and all(t['state']==s for t,s in zip(histories[r['id']],r['states'])) for r in group),
   by_action={a:dict(count=sum(t['target'].split()[0]==a for t in events),correct=sum(t['target'].split()[0]==a and extracted[t['id']]==t['target'] for t in events)) for a in lang.TRAIN})
 oracle={t['id']:t['target'] for t in ct.extraction_items(rows)}
 ceiling,_,_=ct.hybrid_rollout(tracker,rows,oracle)
 return answers,dict(extracted=extracted,histories=histories,failures=failures,extraction=stats,oracle_scores=ct.score(rows,ceiling))


def worker(config):
 import torch,train
 from prepare import Tokenizer
 from mini_world_memory import clear_phase_cache
 torch.set_num_threads(4);train.SOFTCAP=15.;train.LABEL_SMOOTHING=0.
 rows=legacy.read_rows(ROOT/'data/dev.jsonl');tokenizer=Tokenizer.from_directory(str(ROOT/'tokenizer'))
 memory=[];saved=torch.load(ROOT/'baseline.pt',map_location='cpu',weights_only=True)
 model=train.GPT(train.GPTConfig(**legacy.MODEL)).to('mps');model.init_weights();model.float();model.load_state_dict(saved['model_state_dict'])
 del saved
 baseline,details=evaluate(model,rows,tokenizer,memory,'baseline')
 reference=json.loads((ROOT/'baseline_old_predictions.json').read_text())
 if {k:baseline[k] for k in reference}!=reference:raise ValueError('Old baseline generations changed')
 atomic_json(ROOT/'baseline_predictions.json',baseline);atomic_json(ROOT/'baseline_details.json',details)
 del model;memory.append(clear_phase_cache('after_baseline_model_release'))
 atomic_json(ROOT/'baseline_evaluation.json',dict(scores=ct.score(rows,baseline),old_predictions_match=True,memory=memory))
 # Reuse the unchanged training loop/optimizer. Fresh initialization reseeds itself.
 legacy.hybrid_eval=evaluate
 original_reader=legacy.read_rows
 if config['smoke']:
  def small_reader(path):
   group=original_reader(path)
   if path.name=='train.jsonl':return group[:16]
   if path.name=='dev.jsonl':return [r for c in sorted({r['category'] for r in group}) for r in [x for x in group if x['category']==c][:2]]
   return group
  legacy.read_rows=small_reader
 actual=dict(config,smoke=False)
 legacy.worker(actual)
 r=json.loads((ROOT/'result.json').read_text());r['config']=config
 primary=[r for r in rows if not r['category'].startswith('old_')]
 predictions=json.loads((ROOT/'predictions.json').read_text())
 if config['smoke']:primary=[r for r in primary if r['id'] in predictions]
 newscore=ct.score(primary,{r['id']:predictions[r['id']] for r in primary})
 oldscore=ct.score(primary,{r['id']:baseline[r['id']] for r in primary})
 r.update(primary_scores=newscore,baseline_primary_scores=oldscore,
  primary_gates={c:s['accuracy']>=.95 and s['pair_accuracy']>=.9 for c,s in newscore.items() if c!='overall'},
  primary_improvement=newscore['overall']['accuracy']-oldscore['overall']['accuracy'])
 r['primary_passed']=all(r['primary_gates'].values()) and r['training_scores']['overall']['accuracy']>=.95
 atomic_json(ROOT/'result.json',r)
 print(json.dumps({k:r[k] for k in ('primary_scores','baseline_primary_scores','primary_improvement','primary_passed')}),flush=True)


def launch(seed,smoke):
 from scripts.run_reconstructed import supervise
 data=prepare();baseline=ROOT/'runs'/BASELINES[seed];meta=json.loads((baseline/'run.json').read_text())
 if meta['status']!='completed':raise ValueError('Incomplete baseline')
 for n,h in {**meta['files_sha256'],**meta['outputs_sha256']}.items():
  if file_digest(baseline/n)!=h:raise ValueError('Baseline changed: '+n)
 for n in ('train.py','prepare.py','curated_tracking.py','entity_tracker.py','scripts/run_curated_tracking.py','scripts/train_tracking_trace.py','training_continuation.py'):
  if file_digest(ROOT/n)!=file_digest(baseline/n):raise ValueError('Core source differs: '+n)
 run=ROOT/'runs'/('extraction-language-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
 for n in meta['files_sha256']:
  if n=='config.json' or n.startswith('data/'):continue
  target=run/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(baseline/n,target)
 for n in ('extraction_language.py','scripts/run_extraction_language.py','docs/EXTRACTION_LANGUAGE.md'):
  target=run/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,target)
 shutil.copytree(data,run/'data');shutil.copy2(baseline/'training_checkpoint.pt',run/'baseline.pt')
 shutil.copy2(baseline/'predictions.json',run/'baseline_old_predictions.json')
 config=dict(arm='hybrid',seed=seed,smoke=smoke,steps=20 if smoke else 2000,seconds=30 if smoke else 180)
 atomic_json(run/'config.json',config)
 record=dict(status='running',baseline=baseline.name,baseline_run_sha256=file_digest(baseline/'run.json'),config=config,
  files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
 atomic_json(run/'run.json',record);print('Run:',run,flush=True)
 code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/run_extraction_language.py'),'--worker'],run,run/'run.log',config['seconds']+900)
 record.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
 if code==0:
  record['outputs_sha256']={n:file_digest(run/n) for n in ('result.json','training_checkpoint.pt','predictions.json','details.json','train_predictions.json','train_details.json','initial_predictions.json','baseline_predictions.json','baseline_details.json','baseline_evaluation.json')}
 if file_digest(baseline/'run.json')!=record['baseline_run_sha256'] or file_digest(baseline/'training_checkpoint.pt')!=record['files_sha256']['baseline.pt']:raise ValueError('Baseline mutated')
 atomic_json(run/'run.json',record)
 if code:raise SystemExit(code)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seed',type=int,choices=[42,43],default=42);p.add_argument('--smoke',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--worker',action='store_true');a=p.parse_args()
 if a.worker:worker(json.loads((ROOT/'config.json').read_text()))
 elif a.check:print((prepare()/'manifest.json').read_text())
 else:launch(a.seed,a.smoke)
