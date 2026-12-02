"""Verify saved structured runs, comparison baselines, batch accounting and replay."""
import argparse
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import torch
import structured_extraction as se
import curated_tracking as ct
import extraction_language as lang
from entity_tracker import EntityTracker
from prepare import Tokenizer
from training_continuation import StatefulBatches
from run_support import atomic_json, file_digest
from scripts.run_structured_extraction import verify_snapshot, comparison, BASELINES
from scripts.run_curated_tracking import read_rows, MODEL


def summarize_states(rows,details):
    return {category:dict(stories=len(group),invalid=sum(r['id'] in details['failures'] for r in group),
             whole_states_correct=sum(len(details['histories'][r['id']])==len(r['states']) and
                 all(h['state']==s for h,s in zip(details['histories'][r['id']],r['states'])) for r in group))
            for category in ['overall']+sorted({r['category'] for r in rows})
            for group in [rows if category=='overall' else [r for r in rows if r['category']==category]]}


def verify(path):
    meta=verify_snapshot(path);result=json.loads((path/'result.json').read_text());seed=result['config']['seed']
    if result['config']['smoke'] or result['steps']!=2000:raise ValueError('Need completed full budget')
    if meta['baseline']!=BASELINES[seed]:raise ValueError('Wrong baseline')
    baseline=ROOT/'runs'/meta['baseline'];verify_snapshot(baseline)
    if file_digest(baseline/'run.json')!=meta['baseline_run_sha256']:raise ValueError('Parent record changed')
    for name in ('structured_extraction.py','scripts/run_structured_extraction.py','train.py','curated_tracking.py','entity_tracker.py'):
        if file_digest(ROOT/name)!=file_digest(path/name):raise ValueError('Current/source mismatch: '+name)
    pack={s:read_rows(path/'data'/(s+'.jsonl')) for s in ('train','dev')}
    if pack!=lang.build():raise ValueError('Dataset regeneration differs')
    lang.audit(pack)
    for split in pack:
        if file_digest(path/'data'/(split+'.jsonl'))!=file_digest(baseline/'data'/(split+'.jsonl')):raise ValueError('Baseline data differs')
    for name in ('predictions','details'):
        if file_digest(path/('baseline_'+name+'.json'))!=file_digest(baseline/(name+'.json')):raise ValueError('Baseline copy differs')
    saved=torch.load(path/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    model=se.StructuredExtractor(MODEL);model.load_state_dict(saved['model_state_dict'])
    if sum(p.numel() for p in model.parameters())!=result['parameters']:raise ValueError('Parameter count differs')
    if saved['steps']!=2000 or any(int(v['step'])!=2000 for v in saved['optimizer_state_dict']['state'].values()):raise ValueError('Adam steps differ')
    tokenizer=Tokenizer.from_directory(str(path/'tokenizer'))
    items=se.training_items(pack['train'],tokenizer);batches=StatefulBatches(items,16,seed)
    events=sum(len(next(batches)) for _ in range(2000))
    if batches.state_dict()!=saved['batch_state']:raise ValueError('Batch replay differs')
    if events!=result['event_occurrences'] or 3*events!=result['supervised_labels'] or saved['supervised_tokens']!=3*events:raise ValueError('Label accounting differs')
    parent_checkpoint=torch.load(baseline/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    if parent_checkpoint['batch_state']!=saved['batch_state']:raise ValueError('Event exposure differs from generative baseline')
    tracker_saved=torch.load(path/'tracker.pt',map_location='cpu',weights_only=True)
    tracker=EntityTracker(**tracker_saved['model_config']);tracker.load_state_dict(tracker_saved['model_state_dict']);tracker.eval()
    tracker_before={k:v.clone() for k,v in tracker.state_dict().items()}
    for split,prefix,score_key in [('train','train_','training_scores'),('dev','','scores')]:
        rows=pack[split];pred=json.loads((path/(prefix+'predictions.json')).read_text());details=json.loads((path/(prefix+'details.json')).read_text())
        answers,histories,failures=ct.hybrid_rollout(tracker,rows,details['extracted'])
        if (answers,histories,failures)!=(pred,details['histories'],details['failures']):raise ValueError('Tracker replay differs')
        if se.field_scores(rows,details['extracted'])!=details['fields']:raise ValueError('Fields differ')
        if ct.score(rows,pred)!=result[score_key]:raise ValueError('Scores differ')
    baseline_predictions=json.loads((path/'baseline_predictions.json').read_text())
    baseline_details=json.loads((path/'baseline_details.json').read_text())
    ba,bh,bf=ct.hybrid_rollout(tracker,pack['dev'],baseline_details['extracted'])
    if (ba,bh,bf)!=(baseline_predictions,baseline_details['histories'],baseline_details['failures']):raise ValueError('Baseline replay differs')
    if any(not torch.equal(tracker_before[k],v) for k,v in tracker.state_dict().items()):raise ValueError('Tracker changed')
    comp=comparison(pack['dev'],pred,baseline_predictions)
    if comp!=result['comparison']:raise ValueError('Comparison differs')
    train_details=json.loads((path/'train_details.json').read_text())
    return dict(run=path.name,seed=seed,parameters=result['parameters'],steps=result['steps'],training_seconds=result['training_seconds'],
                supervised_labels=result['supervised_labels'],event_occurrences=events,comparison=comp,
                training=result['training_scores'],training_fields=train_details['fields'],
                all_scores=result['scores'],baseline_all_scores=ct.score(pack['dev'],baseline_predictions),
                fields=details['fields'],baseline_fields=se.field_scores(pack['dev'],baseline_details['extracted']),
                states=summarize_states(pack['dev'],details),baseline_states=summarize_states(pack['dev'],baseline_details),
                memory=result['memory'],full_reload_matches=result['full_reload_matches'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('runs',nargs=2,type=Path);a=p.parse_args()
    results=[verify(path.resolve()) for path in a.runs]
    if {r['seed'] for r in results}!={42,43}:raise ValueError('Require both seeds')
    result=dict(runs=results,improvement_passed=all(r['comparison']['improvement_passed'] for r in results),
                reliability_passed=all(r['comparison']['reliability_passed'] and r['training']['overall']['accuracy']>=.95 for r in results),
                final_test_read=False,verified='Source/data/output hashes, dataset regeneration, exact event batch exposure, Adam counters, field/story scores and full tracker replay. Workers regenerated all development triples/answers after reload; reporter replays saved triples.')
    atomic_json(ROOT/'docs/records/structured-extraction-result.json',result)
    print(json.dumps(dict(improvement_passed=result['improvement_passed'],reliability_passed=result['reliability_passed'],runs=[dict(run=r['run'],comparison=r['comparison']) for r in results])))
