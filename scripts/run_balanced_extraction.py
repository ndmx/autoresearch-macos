"""Balanced-data adapter; original structured model/training implementation unchanged."""
import argparse,json,shutil,sys,uuid
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
import balanced_extraction as bal
import structured_extraction as se
import curated_tracking as ct
from scripts import run_structured_extraction as old
from scripts import run_curated_tracking as legacy
from scripts.evaluate_entity_swaps import PARENTS
import entity_swap_diagnostic as diag
ORIGINAL_COMPARISON=old.comparison


def comparison(rows,predictions,baseline):
    known=[r for r in rows if r['category']!='fresh_syntax'];fresh=[r for r in rows if r['category']=='fresh_syntax']
    result=ORIGINAL_COMPARISON(known,predictions,baseline)
    score=lambda group,p:ct.score(group,{r['id']:p[r['id']] for r in group})
    allnew=score(known,predictions);allold=score(known,baseline)
    result['no_old_regressions']=all(allnew[c]['accuracy']>=allold[c]['accuracy'] for c in ('old_wording','old_both'))
    if fresh:
        result['fresh']=score(fresh,predictions);result['baseline_fresh']=score(fresh,baseline)
        result['confirmation_passed']=result['fresh']['overall']['accuracy']>=result['baseline_fresh']['overall']['accuracy']
    else:result['confirmation_passed']=None
    result['accepted']=result['improvement_passed'] and result['no_old_regressions'] and result['confirmation_passed'] is True
    return result


def worker(config):
    import torch
    from prepare import Tokenizer
    from mini_world_memory import clear_phase_cache
    torch.set_num_threads(4)
    tokenizer=Tokenizer.from_directory(str(ROOT/'tokenizer'))
    training=legacy.read_rows(ROOT/'data/train.jsonl');dev=legacy.read_rows(ROOT/'data/dev.jsonl')
    cases=json.loads((ROOT/'balanced_cases.json').read_text());fresh=json.loads((ROOT/'fresh.json').read_text())
    grid=diag.build(); tracker=legacy.load_tracker()
    saved=torch.load(ROOT/'parent.pt',map_location='cpu',weights_only=True)
    model=se.StructuredExtractor(saved['model_config']).to('mps');model.load_state_dict(saved['model_state_dict'])
    baseline,details=old.evaluate(model,dev,tokenizer,tracker)
    if baseline!=json.loads((ROOT/'parent_predictions.json').read_text()) or details['extracted']!=json.loads((ROOT/'parent_details.json').read_text())['extracted']:raise ValueError('Parent replay differs')
    if not config['smoke']:
        fp,fd=old.evaluate(model,fresh,tokenizer,tracker);baseline.update(fp)
        atomic_json(ROOT/'baseline_fresh_details.json',fd)
    raw_grid=se.predict(model,se.observations(grid,tokenizer),tokenizer.get_bos_token_id())
    atomic_json(ROOT/'baseline_grid.json',raw_grid);atomic_json(ROOT/'baseline_predictions.json',baseline)
    del model,saved
    baseline_memory=clear_phase_cache('after_baseline_release')
    reader=legacy.read_rows
    def read(path):
        rows=reader(path)
        if path.name=='dev.jsonl' and not config['smoke']:rows=rows+fresh
        return rows
    legacy.read_rows=read
    def examples(rows,t):return bal.encode_cases(cases[:64] if config['smoke'] else cases,t)
    se.training_items=examples;old.comparison=comparison
    old.worker(config)
    r=json.loads((ROOT/'result.json').read_text())
    saved=torch.load(ROOT/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    model=se.StructuredExtractor(saved['model_config']).to('mps');model.load_state_dict(saved['model_state_dict'])
    raw=se.predict(model,se.observations(grid,tokenizer),tokenizer.get_bos_token_id())
    trained=se.predict(model,se.observations(cases,tokenizer),tokenizer.get_bos_token_id())
    atomic_json(ROOT/'grid_predictions.json',raw);atomic_json(ROOT/'balanced_predictions.json',trained)
    r['grid']=diag.summarize(grid,raw);r['baseline_grid']=diag.summarize(grid,raw_grid)
    r['balanced_training']=dict(count=len(cases),exact=sum(trained[c['id']+':0']==c['expected'] for c in cases))
    r['data_audit']=bal.audit(training,cases)
    r['original_story_scores']=r.pop('training_scores')
    del model,saved
    r['memory']=[baseline_memory]+r['memory']+[clear_phase_cache('after_grid_release')]
    atomic_json(ROOT/'result.json',r)


def launch(seed,smoke):
    from scripts.run_reconstructed import supervise
    parent=ROOT/'runs'/PARENTS[seed];meta=old.verify_snapshot(parent)
    for name in ('structured_extraction.py','scripts/run_structured_extraction.py','train.py','curated_tracking.py'):
        if file_digest(ROOT/name)!=file_digest(parent/name):raise ValueError('Common source differs')
    training=legacy.read_rows(parent/'data/train.jsonl');dev=legacy.read_rows(parent/'data/dev.jsonl')
    cases=bal.balanced_cases(training);audit=bal.audit(training,cases);fresh=bal.fresh_rows(dev)
    known={ct.event_prompt(c,c['story']) for c in cases}
    if any(ct.event_prompt(r,t) in known for r in fresh for t in r['story'].splitlines()):raise ValueError('Confirmation leakage')
    run=ROOT/'runs'/('balanced-extraction-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for name in meta['files_sha256']:
        if name=='config.json' or name.startswith('baseline'):continue
        target=run/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(parent/name,target)
    for name in ('balanced_extraction.py','entity_swap_diagnostic.py','scripts/evaluate_entity_swaps.py','scripts/run_balanced_extraction.py','docs/BALANCED_EXTRACTION.md'):
        target=run/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
    for source,target in [('training_checkpoint.pt','parent.pt'),('predictions.json','parent_predictions.json'),('details.json','parent_details.json')]:shutil.copy2(parent/source,run/target)
    atomic_json(run/'balanced_cases.json',cases);atomic_json(run/'fresh.json',fresh)
    config=dict(seed=seed,smoke=smoke,steps=20 if smoke else 2000,seconds=30 if smoke else 180)
    atomic_json(run/'config.json',config)
    record=dict(status='running',parent=parent.name,parent_record_sha256=file_digest(parent/'run.json'),config=config,audit=audit,files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
    atomic_json(run/'run.json',record);print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/run_balanced_extraction.py'),'--worker'],run,run/'run.log',config['seconds']+600)
    record.update(status='completed' if code==0 else 'timed_out' if timed_out else 'interrupted' if stopped else 'failed',exit_code=code)
    if code==0:record['outputs_sha256']={p.name:file_digest(p) for p in run.iterdir() if p.is_file() and p.name not in record['files_sha256'] and p.name not in ('run.json','run.log')}
    old.verify_snapshot(parent)
    if file_digest(parent/'run.json')!=record['parent_record_sha256']:raise ValueError('Parent changed')
    atomic_json(run/'run.json',record)
    if code:raise SystemExit(code)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,choices=[42,43],default=42);p.add_argument('--smoke',action='store_true');p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:worker(json.loads((ROOT/'config.json').read_text()))
    else:launch(a.seed,a.smoke)
