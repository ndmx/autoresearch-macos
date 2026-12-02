"""Verify balanced training provenance, matched exposure and saved inference."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import torch
import balanced_extraction as bal
import entity_swap_diagnostic as diag
import structured_extraction as se
import curated_tracking as ct
from prepare import Tokenizer
from entity_tracker import EntityTracker
from training_continuation import StatefulBatches
from run_support import atomic_json,file_digest
from scripts.run_structured_extraction import verify_snapshot
from scripts.run_balanced_extraction import comparison
from scripts.run_curated_tracking import read_rows


def verify(path):
    meta=verify_snapshot(path);r=json.loads((path/'result.json').read_text());parent=ROOT/'runs'/meta['parent'];verify_snapshot(parent)
    if r['config']['smoke'] or r['steps']!=2000:raise ValueError('Need full run')
    if file_digest(parent/'run.json')!=meta['parent_record_sha256']:raise ValueError('Parent record changed')
    for n in ('balanced_extraction.py','scripts/run_balanced_extraction.py','structured_extraction.py','entity_swap_diagnostic.py','train.py'):
        if file_digest(ROOT/n)!=file_digest(path/n):raise ValueError('Source drift')
    if file_digest(parent/'training_checkpoint.pt')!=file_digest(path/'parent.pt'):raise ValueError('Parent checkpoint differs')
    for name in ('initial_predictions.json','initial_details.json'):
        if json.loads((parent/name).read_text())!=json.loads((path/name).read_text()):raise ValueError('Initial control differs')
    training=read_rows(path/'data/train.jsonl');known=read_rows(path/'data/dev.jsonl')
    cases=json.loads((path/'balanced_cases.json').read_text());fresh=json.loads((path/'fresh.json').read_text());dev=known+fresh
    if cases!=bal.balanced_cases(training) or fresh!=bal.fresh_rows(known):raise ValueError('Data regeneration differs')
    if bal.audit(training,cases)!=r['data_audit']:raise ValueError('Audit differs')
    for split in ('train','dev'):
        if file_digest(parent/'data'/(split+'.jsonl'))!=file_digest(path/'data'/(split+'.jsonl')):raise ValueError('Original data changed')
    tokenizer=Tokenizer.from_directory(str(path/'tokenizer'));items=bal.encode_cases(cases,tokenizer)
    batch=StatefulBatches(items,16,r['config']['seed']);events=sum(len(next(batch)) for _ in range(2000))
    saved=torch.load(path/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    original=torch.load(path/'parent.pt',map_location='cpu',weights_only=True)
    if saved['batch_state']!=batch.state_dict() or saved['batch_state']!=original['batch_state']:raise ValueError('Batch schedule differs')
    if events!=32000 or r['event_occurrences']!=events or r['supervised_labels']!=3*events or saved['supervised_tokens']!=3*events:raise ValueError('Supervision differs')
    if saved['steps']!=2000 or any(int(v['step'])!=2000 for v in saved['optimizer_state_dict']['state'].values()):raise ValueError('Adam differs')
    model=se.StructuredExtractor(saved['model_config']);model.load_state_dict(saved['model_state_dict'])
    if sum(p.numel() for p in model.parameters())!=r['parameters']:raise ValueError('Model size differs')
    tracker_saved=torch.load(path/'tracker.pt',map_location='cpu',weights_only=True)
    tracker=EntityTracker(**tracker_saved['model_config']);tracker.load_state_dict(tracker_saved['model_state_dict']);tracker.eval()
    for rows,prefix,key in ((training,'train_','original_story_scores'),(dev,'','scores')):
        pred=json.loads((path/(prefix+'predictions.json')).read_text());details=json.loads((path/(prefix+'details.json')).read_text())
        answers,histories,failures=ct.hybrid_rollout(tracker,rows,details['extracted'])
        if (answers,histories,failures)!=(pred,details['histories'],details['failures']):raise ValueError('Tracker replay differs')
        if ct.score(rows,pred)!=r[key] or se.field_scores(rows,details['extracted'])!=details['fields']:raise ValueError('Scores differ')
    baseline=json.loads((path/'baseline_predictions.json').read_text())
    for rows,name in ((known,'parent_details.json'),(fresh,'baseline_fresh_details.json')):
        bd=json.loads((path/name).read_text());a,h,f=ct.hybrid_rollout(tracker,rows,bd['extracted'])
        if a!={row['id']:baseline[row['id']] for row in rows} or h!=bd['histories'] or f!=bd['failures']:raise ValueError('Baseline replay differs')
    if comparison(dev,pred,baseline)!=r['comparison']:raise ValueError('Comparison differs')
    grid=diag.build()
    for name,key in (('grid_predictions.json','grid'),('baseline_grid.json','baseline_grid')):
        if diag.summarize(grid,json.loads((path/name).read_text()))!=r[key]:raise ValueError('Grid scores differ')
    trained=json.loads((path/'balanced_predictions.json').read_text())
    if r['balanced_training']!=dict(count=len(cases),exact=sum(trained[c['id']+':0']==c['expected'] for c in cases)):raise ValueError('Training scores differ')
    r['run']=path.name
    return r

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('runs',nargs=2,type=Path);a=p.parse_args();results=[verify(p.resolve()) for p in a.runs]
    if {r['config']['seed'] for r in results}!={42,43}:raise ValueError('Require both seeds')
    report=dict(runs=results,accepted=all(r['comparison']['accepted'] for r in results),reliability=all(r['comparison']['reliability_passed'] for r in results),final_test_read=False,
                verified='Hashes, regenerated balanced inputs/confirmation, matched batch/action/template exposure, Adam counters, balanced training and grid scores, and full old/fresh tracker replay. Workers regenerate all720 development triples/histories after reload.')
    atomic_json(ROOT/'docs/records/balanced-extraction-result.json',report)
    print(json.dumps(dict(accepted=report['accepted'],reliability=report['reliability'],runs=[dict(run=r['run'],comparison=r['comparison']) for r in results])))
