"""Read-only verification of continuation snapshots and their matched parents."""
import argparse,json,sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json,config_digest
from scripts.continue_curated_tracking import verify_parent,equal_tree,close_tree
from scripts.run_curated_tracking import read_rows
import curated_tracking as ct


def verify(path):
    meta=json.loads((path/'run.json').read_text());r=json.loads((path/'result.json').read_text())
    if meta['status']!='completed':raise ValueError('Incomplete run')
    for n,h in {**meta['files_sha256'],**meta['outputs_sha256']}.items():
        if file_digest(path/n)!=h:raise ValueError('Snapshot changed: '+n)
    parent=ROOT/'runs'/meta['parent'];pm,pc=verify_parent(parent,r['config']['seed'])
    if file_digest(parent/'run.json')!=meta['parent_run_sha256']:raise ValueError('Parent metadata changed')
    if file_digest(parent/'training_checkpoint.pt')!=file_digest(path/'resume.pt'):raise ValueError('Not original weights')
    for n in pm['files_sha256']:
        if n!='config.json' and file_digest(parent/n)!=file_digest(path/n):raise ValueError('Parent source/data differs')
    if json.loads((path/'initial_predictions.json').read_text())!=json.loads((parent/'predictions.json').read_text()):raise ValueError('Initial generations differ')
    if r['config']['smoke']:
        a=torch.load(path/'uninterrupted.pt',weights_only=True);b=torch.load(path/'split.pt',weights_only=True)
        if not close_tree(a['model_state_dict'],b['model_state_dict'],1e-6):raise ValueError('Model equivalence failed')
        if not close_tree(a['optimizer_state_dict'],b['optimizer_state_dict'],1e-7):raise ValueError('Adam equivalence failed')
        if not all(equal_tree(a[k],b[k]) for k in a if k not in ('model_state_dict','optimizer_state_dict')):raise ValueError('Other state differs')
        return dict(run=path.name,seed=r['config']['seed'],smoke=True,comparison=r['equivalence_comparison'])
    saved=torch.load(path/'training_checkpoint.pt',weights_only=True);old=torch.load(path/'resume.pt',weights_only=True)
    if saved['identity']!=old['identity'] or saved['identity']!=config_digest(pc):raise ValueError('Identity changed')
    if saved['steps']!=r['steps'] or saved['batch_state']['batches_seen']!=r['steps']:raise ValueError('Steps mismatch')
    if {int(s['step']) for s in saved['optimizer_state_dict']['state'].values()}!={r['steps']}:raise ValueError('Adam steps differ')
    from prepare import Tokenizer
    from training_continuation import StatefulBatches
    tokenizer=Tokenizer.from_directory(str(path/'tokenizer'))
    training=read_rows(path/'data/train.jsonl');rows=read_rows(path/'data/dev.jsonl')
    if ct.build()!=dict(train=training,dev=rows):raise ValueError('Data changed')
    examples=ct.examples(training,'curated',tokenizer);batches=StatefulBatches(examples,16,r['config']['seed'])
    batches.load_state_dict(old['batch_state']);tokens=old['supervised_tokens'];first=None
    for _ in range(r['updates']):
        selected=next(batches)
        if first is None:first=[e['id'] for e in selected]
        tokens+=sum(sum(y!=-1 for y in e['y']) for e in selected)
    if first!=r['first_batch_ids'] or batches.state_dict()!=saved['batch_state']:raise ValueError('Batch continuation differs')
    if tokens!=saved['supervised_tokens'] or tokens!=r['supervised_tokens']:raise ValueError('Token counts differ')
    if equal_tree(old['model_state_dict'],saved['model_state_dict']):raise ValueError('Weights did not change')
    for group,name,key in [(rows,'predictions.json','scores'),(training,'train_predictions.json','training_scores')]:
        if ct.score(group,json.loads((path/name).read_text()))!=r[key]:raise ValueError('Scores differ')
    gates={c:s['accuracy']>=.95 and s['pair_accuracy']>=.9 for c,s in r['scores'].items() if c!='overall'}
    gates['training']=r['training_scores']['overall']['accuracy']>=.95
    if gates!=r['gates'] or all(gates.values())!=r['passed']:raise ValueError('Gates differ')
    previous=json.loads((parent/'result.json').read_text())
    return dict(run=path.name,parent=parent.name,seed=r['config']['seed'],smoke=False,steps=r['steps'],updates=r['updates'],
        training_seconds=r['training_seconds'],additional_target_tokens=r['additional_target_tokens'],
        scores=r['scores'],training_scores=r['training_scores'],before_scores=previous['scores'],before_training=previous['training_scores'],
        gates=gates,passed=r['passed'],driver_peak_sampled_bytes=max(m[k]['driver_bytes'] for m in r['memory'] for k in ('before','after')),
        end_memory=r['memory'][-1]['after'])


def main():
    p=argparse.ArgumentParser();p.add_argument('runs',nargs=4,type=Path);a=p.parse_args()
    records=[verify(path.resolve()) for path in a.runs]
    if {(r['seed'],r['smoke']) for r in records}!={(s,t) for s in (42,43) for t in (False,True)}:raise ValueError('Need two full and two smoke runs')
    full=[r for r in records if not r['smoke']]
    report=dict(runs=records,both_passed=all(r['passed'] for r in full),both_reached_5000=all(r['steps']==5000 for r in full),
        final_test_read=False,verification='Snapshot and parent hashes; identical inherited source/data; exact parent generations; full optimizer/batch continuation and token count; saved scores; numerical split equivalence.',
        limitation='Post-GPU-update equivalence uses documented numerical tolerances, not bit identity. Worker reloads all final dev generations; reporter independently rescores saved outputs, not GPT inference.')
    atomic_json(ROOT/'docs/records/curated-continuation-result.json',report)
    for r in full:print(json.dumps(r,indent=2))

if __name__=='__main__':main()
