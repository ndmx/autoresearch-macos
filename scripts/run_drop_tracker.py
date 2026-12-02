"""Bounded drop-capability extension with strict preservation gates."""
import argparse,json,shutil,sys,time,uuid
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import torch
from torch.nn import functional as F
import drop_tracker as d
import entity_stress as stress
from entity_tracker import EntityTracker
from training_continuation import StatefulBatches,capture
from run_support import atomic_json,atomic_checkpoint,file_digest,config_digest
from scripts.run_structured_extraction import verify_snapshot
PARENTS={42:'entity-tracker-20260925T125828Z-7c657a',43:'entity-tracker-20260925T125903Z-85331d'}
STRESS='entity-stress-20260925T131134Z-d53b82'


def perfect(s):return all(x['all_states_and_answers_correct']==x['stories'] for x in s['groups'].values()) and s['pairs']['count']==s['pairs']['both_correct']


def local_predictions(model,table):
    states,answers=d.predict_updates(model,[r['names'] for r in table],list(d.ROOMS),[r['previous'] for r in table],[r['event'] for r in table])
    return {r['id']:dict(state=s,answer=a) for r,s,a in zip(table,states,answers)}


def local_score(table,p):
    return {action:dict(count=len(group),correct=sum(p[r['id']]==dict(state=r['state'],answer=r['answer']) for r in group))
            for action in ['overall','move','place','pick_up','drop'] for group in [table if action=='overall' else [r for r in table if r['action']==action]]}


def worker(config):
    torch.set_num_threads(1);torch.manual_seed(config['seed'])
    table=json.loads((ROOT/'local.json').read_text());old=json.loads((ROOT/'old.json').read_text());new=json.loads((ROOT/'new.json').read_text())
    saved=torch.load(ROOT/'parent.pt',map_location='cpu',weights_only=True)
    parent=EntityTracker(**saved['model_config']);parent.load_state_dict(saved['model_state_dict'])
    before=stress.rollout(parent,old)
    if before!=json.loads((ROOT/'parent_predictions.json').read_text()) or not perfect(stress.score(old,before)):raise ValueError('Frozen baseline reproduction failed')
    model=d.DropTracker(**saved['model_config']);model.initialize_from(saved['model_state_dict'])
    if d.rollout(model,old)!=before:raise ValueError('Warm initialization changed old behavior')
    initial=local_predictions(model,table);initial_new=d.rollout(model,new)
    tensors=d.tensors(table);optimizer=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=0.)
    batches=StatefulBatches([dict(id=r['id'],index=i) for i,r in enumerate(table)],32,config['seed'])
    start=time.monotonic();steps=0;labels=0;losses=[]
    while steps<config['steps'] and time.monotonic()-start<config['seconds']:
        idx=[r['index'] for r in next(batches)];x,y,rx,a=[v[idx] for v in tensors]
        optimizer.zero_grad(set_to_none=True)
        loss=F.cross_entropy(model.update_logits(x).flatten(0,1),y.flatten())+F.cross_entropy(model.answer_logits(rx),a)
        if not torch.isfinite(loss):raise ValueError('Nonfinite loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True);optimizer.step()
        steps+=1;labels+=4*len(idx);losses.append(float(loss.detach()))
    elapsed=time.monotonic()-start
    cp=capture(model,optimizer,batches,config_digest(config),steps,labels,'cpu');cp.update(model_config=saved['model_config'],feature_count=15,label_unit='categorical_targets')
    atomic_checkpoint(ROOT/'training_checkpoint.pt',cp)
    pred={name:d.rollout(model,rows) for name,rows in [('old',old),('new',new)]};local=local_predictions(model,table)
    restored=d.DropTracker(**saved['model_config']);restored.load_state_dict(torch.load(ROOT/'training_checkpoint.pt',map_location='cpu',weights_only=True)['model_state_dict'])
    if any(d.rollout(restored,rows)!=pred[name] for name,rows in [('old',old),('new',new)]):raise ValueError('Reload mismatch')
    zero=d.DropTracker();
    with torch.no_grad():
        for parameter in zero.parameters():parameter.zero_()
    scores={name:stress.score(rows,pred[name]) for name,rows in [('old',old),('new',new)]};ls=local_score(table,local)
    result=dict(config=config,steps=steps,parameters=sum(p.numel() for p in model.parameters()),training_seconds=elapsed,labels=labels,losses=losses,
                scores=scores,local_scores=ls,initial_local_scores=local_score(table,initial),initial_new_scores=stress.score(new,initial_new),
                zero_new_scores=stress.score(new,d.rollout(zero,new)),old_baseline_reproduced=True,initial_old_unchanged=True,reload_matches=True,
                passed=perfect(scores['old']) and perfect(scores['new']) and ls['overall']['correct']==ls['overall']['count'],final_test_read=False)
    for name,data in [('result',result),('old_predictions',pred['old']),('new_predictions',pred['new']),('local_predictions',local),('initial_local',initial),('initial_new',initial_new)]:atomic_json(ROOT/(name+'.json'),data)
    print(json.dumps({k:result[k] for k in ('steps','parameters','training_seconds','local_scores','passed')}),flush=True)


def launch(seed,smoke):
    from scripts.run_reconstructed import supervise
    parent=ROOT/'runs'/PARENTS[seed];meta=verify_snapshot(parent);reference=ROOT/'runs'/STRESS;verify_snapshot(reference)
    for name in ('entity_tracker.py','lessons/mini_world.py'):
        if file_digest(ROOT/name)!=file_digest(parent/name):raise ValueError('Baseline source drift')
    run=ROOT/'runs'/('drop-tracker-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    sources=list(ROOT.glob('*.py'))
    for folder in ('scripts','lessons'):sources+=list((ROOT/folder).glob('*.py'))
    sources+=[ROOT/'docs/DROP_TRACKING.md',ROOT/'pyproject.toml',ROOT/'uv.lock',ROOT/'experiment.json']
    for p in sources:
        target=run/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    shutil.copy2(parent/'training_checkpoint.pt',run/'parent.pt')
    shutil.copy2(reference/f'predictions-{0 if seed==42 else 1}.json',run/'parent_predictions.json')
    old=[json.loads(l) for l in (reference/'data/stories.jsonl').read_text().splitlines()]
    atomic_json(run/'old.json',old);atomic_json(run/'new.json',d.build_stories());atomic_json(run/'local.json',d.local_table())
    config=dict(seed=seed,smoke=smoke,steps=20 if smoke else 5000,seconds=30)
    atomic_json(run/'config.json',config)
    record=dict(status='running',parent=parent.name,parent_record_sha256=file_digest(parent/'run.json'),reference=reference.name,reference_record_sha256=file_digest(reference/'run.json'),config=config,
                files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
    atomic_json(run/'run.json',record);print('Run:',run,flush=True)
    code,stopped,timedout=supervise([sys.executable,'-u',str(run/'scripts/run_drop_tracker.py'),'--worker'],run,run/'run.log',180)
    record.update(status='completed' if code==0 else 'timed_out' if timedout else 'interrupted' if stopped else 'failed',exit_code=code)
    if code==0:record['outputs_sha256']={n:file_digest(run/n) for n in ('training_checkpoint.pt','result.json','old_predictions.json','new_predictions.json','local_predictions.json','initial_local.json','initial_new.json')}
    verify_snapshot(parent);verify_snapshot(reference);atomic_json(run/'run.json',record)
    if code:raise SystemExit(code)


def verify(path):
    m=verify_snapshot(path);r=json.loads((path/'result.json').read_text())
    if r['config']['smoke'] or r['steps']!=5000:raise ValueError('Require full run')
    for n in ('drop_tracker.py','scripts/run_drop_tracker.py','entity_tracker.py','lessons/mini_world.py'):
        if file_digest(path/n)!=file_digest(ROOT/n):raise ValueError('Source mismatch')
    for key in ('parent','reference'):
        p=ROOT/'runs'/m[key];verify_snapshot(p)
        if file_digest(p/'run.json')!=m[key+'_record_sha256']:raise ValueError('Parent record drift')
    table=json.loads((path/'local.json').read_text());new=json.loads((path/'new.json').read_text());old=json.loads((path/'old.json').read_text())
    if table!=d.local_table() or new!=d.build_stories():raise ValueError('Dataset regeneration differs')
    for row in new:
        check=stress.materialize([stress.Event(**e) for e in row['events']],row['names'][:2],row['rooms'],row['names'][2])
        if any(check[k]!=row[k] for k in ('story','states','answers')):raise ValueError('Simulator replay differs')
    saved=torch.load(path/'training_checkpoint.pt',map_location='cpu',weights_only=True);model=d.DropTracker(**saved['model_config']);model.load_state_dict(saved['model_state_dict'])
    if any(int(v['step'])!=5000 for v in saved['optimizer_state_dict']['state'].values()):raise ValueError('Optimizer counters differ')
    for name,rows in [('old',old),('new',new)]:
        p=json.loads((path/(name+'_predictions.json')).read_text())
        if d.rollout(model,rows)!=p or stress.score(rows,p)!=r['scores'][name]:raise ValueError('Full prediction/score replay differs')
    p=local_predictions(model,table)
    if p!=json.loads((path/'local_predictions.json').read_text()) or local_score(table,p)!=r['local_scores']:raise ValueError('Local replay differs')
    batch=StatefulBatches([dict(id=x['id'],index=i) for i,x in enumerate(table)],32,r['config']['seed'])
    labels=sum(4*len(next(batch)) for _ in range(5000))
    if labels!=r['labels'] or batch.state_dict()!=saved['batch_state']:raise ValueError('Batch accounting differs')
    if saved['steps']!=5000 or saved['supervised_tokens']!=labels or sum(v.numel() for v in model.parameters())!=626:raise ValueError('Checkpoint accounting differs')
    expected=perfect(r['scores']['old']) and perfect(r['scores']['new']) and r['local_scores']['overall']['correct']==len(table)
    if expected!=r['passed']:raise ValueError('Gate differs')
    if file_digest(path/'parent.pt')!=file_digest(ROOT/'runs'/m['parent']/'training_checkpoint.pt'):raise ValueError('Parent copy differs')
    return dict(run=path.name,**{k:r[k] for k in r if k!='losses'})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,choices=[42,43],default=42);p.add_argument('--smoke',action='store_true');p.add_argument('--worker',action='store_true');p.add_argument('--verify',nargs=2,type=Path);a=p.parse_args()
    if a.worker:worker(json.loads((ROOT/'config.json').read_text()))
    elif a.verify:
        torch.set_num_threads(1);rs=[verify(p.resolve()) for p in a.verify]
        if {r['config']['seed'] for r in rs}!={42,43}:raise ValueError('Require both seeds')
        result=dict(runs=rs,both_pass=all(r['passed'] for r in rs),final_test_read=False)
        atomic_json(ROOT/'docs/records/drop-tracker-result.json',result);print(json.dumps(dict(both_pass=result['both_pass'],runs=[r['run'] for r in rs])))
    else:launch(a.seed,a.smoke)
