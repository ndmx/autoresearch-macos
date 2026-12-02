"""Verify immutable pilot evidence and recompute all scores without training."""
import json
from pathlib import Path
import sys
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
import curated_tracking as ct
from scripts.run_curated_tracking import read_rows
from entity_tracker import EntityTracker


def verify(path):
    metadata=json.loads((path/'run.json').read_text());result=json.loads((path/'result.json').read_text())
    if metadata['status']!='completed' or result['config']['smoke']:raise ValueError('Requires a completed full run')
    for name,h in {**metadata['files_sha256'],**metadata['outputs_sha256']}.items():
        if file_digest(path/name)!=h:raise ValueError('Snapshot changed: '+name)
    for name in ('curated_tracking.py','entity_tracker.py','scripts/run_curated_tracking.py'):
        if file_digest(ROOT/name)!=file_digest(path/name):raise ValueError('Reporter implementation drift: '+name)
    parent=ROOT/metadata['parent']/'training_checkpoint.pt'
    if file_digest(parent)!=metadata['parent_checkpoint_sha256'] or file_digest(path/'tracker.pt')!=file_digest(parent):raise ValueError('Tracker parent changed')
    rows=read_rows(path/'data/dev.jsonl');training=read_rows(path/'data'/('original.jsonl' if result['config']['arm']=='original' else 'train.jsonl'))
    if ct.build()['dev']!=rows or ct.build()['train']!=read_rows(path/'data/train.jsonl'):raise ValueError('Dataset not reproducible')
    ct.audit(dict(train=read_rows(path/'data/train.jsonl'),dev=rows))
    scores=ct.score(rows,json.loads((path/'predictions.json').read_text()))
    if scores!=result['scores']:raise ValueError('Scores differ')
    gates={c:v['accuracy']>=.95 and v['pair_accuracy']>=.9 for c,v in scores.items() if c!='overall'}
    if gates!=result['gates'] or all(gates.values())!=result['passed']:raise ValueError('Gates differ')
    if ct.score(training,json.loads((path/'train_predictions.json').read_text()))!=result['training_scores']:raise ValueError('Training scores differ')
    saved=torch.load(path/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    if saved['steps']!=result['steps'] or saved['batch_state']['batches_seen']!=result['steps']:raise ValueError('Checkpoint updates differ')
    if saved['supervised_tokens']!=result['supervised_tokens']:raise ValueError('Token counts differ')
    if {int(s['step']) for s in saved['optimizer_state_dict']['state'].values()}!={result['steps']}:raise ValueError('Adam counters differ')
    if sum(v.numel() for k,v in saved['model_state_dict'].items() if k!='rotary_cos' and k!='rotary_sin')<result['parameters']:raise ValueError('Parameter count inconsistent')
    del saved
    if result['config']['arm']=='hybrid':
        frozen=torch.load(path/'tracker.pt',map_location='cpu',weights_only=True)
        tracker=EntityTracker(**frozen['model_config']);tracker.load_state_dict(frozen['model_state_dict'])
        for split,group in [('dev',rows),('train',training)]:
            detail=json.loads((path/('details.json' if split=='dev' else 'train_details.json')).read_text())
            pred,hist,failures=ct.hybrid_rollout(tracker,group,detail['extracted'])
            if hist!=detail['histories'] or failures!=detail['failures']:raise ValueError('Hybrid replay differs')
            expected=json.loads((path/('predictions.json' if split=='dev' else 'train_predictions.json')).read_text())
            if pred!=expected:raise ValueError('Hybrid answers differ')
            for r in group:
                previous=['unknown']*3
                for item in hist[r['id']]:
                    if item['previous']!=previous:raise ValueError('Not own-state rollout')
                    previous=item['state']
            for cat,stats in detail['extraction'].items():
                sub=group if cat=='overall' else [r for r in group if r['category']==cat]
                items=ct.extraction_items(sub)
                exact=sum(detail['extracted'][t['id']]==t['target'] for t in items)
                if stats['exact']!=exact or stats['events']!=len(items):raise ValueError('Extraction score differs')
                if stats['invalid_stories']!=sum(r['id'] in failures for r in sub):raise ValueError('Failure count differs')
                whole=sum(len(hist[r['id']])==len(r['events']) and all(t['state']==s for t,s in zip(hist[r['id']],r['states'])) for r in sub)
                if stats['all_states_correct']!=whole:raise ValueError('State count differs')
            oracle={t['id']:t['target'] for t in ct.extraction_items(group)}
            ceiling,_,_=ct.hybrid_rollout(tracker,group,oracle)
            if ct.score(group,ceiling)!=detail['oracle_scores']:raise ValueError('Oracle differs')
        extra=json.loads((path/'details.json').read_text())['extraction']
    else:extra=None
    memory=result['memory'];sampled_peak=max(m[k]['driver_bytes'] for m in memory for k in ('before','after'))
    return dict(run=path.name,arm=result['config']['arm'],seed=result['config']['seed'],steps=result['steps'],
                training_seconds=result['training_seconds'],target_tokens=result['supervised_tokens'],
                scores=scores,training_scores=result['training_scores'],passed=result['passed'],extraction=extra,
                sampled_driver_peak_bytes=sampled_peak,end_memory=memory[-1]['after'],
                core_sha256={n:file_digest(path/n) for n in ('curated_tracking.py','entity_tracker.py','scripts/run_curated_tracking.py','train.py')},
                evaluation_sha256=file_digest(path/'data/dev.jsonl'))


def main():
    paths=[Path(p).resolve() for p in sys.argv[1:]]
    if len(paths)!=6:raise ValueError('Pass exactly six full run paths')
    rows=[verify(p) for p in paths]
    if {(r['arm'],r['seed']) for r in rows}!={(a,s) for a in ('original','curated','hybrid') for s in (42,43)}:raise ValueError('Missing/duplicate arm')
    if len({json.dumps(r['core_sha256'],sort_keys=True) for r in rows})!=1 or len({r['evaluation_sha256'] for r in rows})!=1:raise ValueError('Unmatched comparison')
    matched=all(r['steps']==2000 for r in rows);by={(r['arm'],r['seed']):r for r in rows};deltas={}
    for seed in (42,43):
        acc=lambda arm:by[arm,seed]['scores']['overall']['accuracy']
        deltas[seed]=dict(curation=acc('curated')-acc('original'),hybrid=acc('hybrid')-acc('curated'))
    report=dict(runs=rows,deltas=deltas,matched_2000_updates=matched,
        curation_improvement_gate=matched and all(d['curation']>=.05 for d in deltas.values()),
        hybrid_improvement_gate=matched and all(d['hybrid']>=.05 for d in deltas.values()),
        reliable_arms=[a for a in ('original','curated','hybrid') if all(by[a,s]['passed'] for s in (42,43))],
        verified='Source/data/output hashes, reproduced datasets, simulator labels, scores, optimizer counters, tracker replay and own-state histories.',
        limitation='Saved GPT generations scored; full GPT inference not rerun by this reporter. Runner checks four reloaded examples per run.',
        final_test_read=False)
    atomic_json(ROOT/'docs/records/curated-tracking-result.json',report)
    print(json.dumps({k:v for k,v in report.items() if k!='runs'},indent=2))
    for r in rows:print(r['arm'],r['seed'],r['steps'],r['scores']['overall'])

if __name__=='__main__':main()
