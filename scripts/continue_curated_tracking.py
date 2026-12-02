"""Faithful, bounded continuation of the two fixed curated-direct checkpoints."""
import argparse,json,shutil,sys,time,uuid
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,atomic_checkpoint,file_digest,config_digest
PARENTS={42:'curated-tracking-20260925T134453Z-549172',43:'curated-tracking-20260925T135001Z-d08f32'}


def equal_tree(a,b):
    import torch
    if isinstance(a,torch.Tensor):return isinstance(b,torch.Tensor) and torch.equal(a,b)
    if type(a)!=type(b):return False
    if isinstance(a,dict):return a.keys()==b.keys() and all(equal_tree(a[k],b[k]) for k in a)
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(equal_tree(x,y) for x,y in zip(a,b))
    return a==b


def close_tree(a,b,atol):
    import torch
    if isinstance(a,torch.Tensor):
        return isinstance(b,torch.Tensor) and a.shape==b.shape and a.dtype==b.dtype and (torch.allclose(a,b,rtol=0,atol=atol) if a.is_floating_point() else torch.equal(a,b))
    if type(a)!=type(b):return False
    if isinstance(a,dict):return a.keys()==b.keys() and all(close_tree(a[k],b[k],atol) for k in a)
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(close_tree(x,y,atol) for x,y in zip(a,b))
    return a==b


def max_tensor_difference(a,b):
    import torch
    if isinstance(a,torch.Tensor):return float((a-b).abs().max()) if a.numel() else 0.
    if isinstance(a,dict):return max((max_tensor_difference(a[k],b[k]) for k in a),default=0.)
    if isinstance(a,(tuple,list)):return max((max_tensor_difference(x,y) for x,y in zip(a,b)),default=0.)
    return 0.


def verify_parent(path,seed):
    meta=json.loads((path/'run.json').read_text());config=json.loads((path/'config.json').read_text())
    if meta['status']!='completed' or config!=dict(arm='curated',seed=seed,smoke=False,steps=2000,seconds=180):
        raise ValueError('Not the declared completed curated parent')
    for n,h in {**meta['files_sha256'],**meta['outputs_sha256']}.items():
        if file_digest(path/n)!=h:raise ValueError('Changed parent: '+n)
    return meta,config


def worker(config):
    import torch,train
    import curated_tracking as ct
    from scripts.run_curated_tracking import MODEL,read_rows,TOKEN_HASH
    from training_continuation import StatefulBatches,capture,restore,cpu_tree
    from mini_world_data import batch
    from scripts.train_tracking_trace import predict
    from prepare import Tokenizer
    from mini_world_memory import clear_phase_cache
    torch.set_num_threads(4);torch.manual_seed(config['seed']);train.SOFTCAP=15.;train.LABEL_SMOOTHING=0.
    parent_config=json.loads((ROOT/'parent_config.json').read_text());identity=config_digest(parent_config)
    saved=torch.load(ROOT/'resume.pt',map_location='cpu',weights_only=True)
    if saved['steps']!=2000 or saved['model_config']!=MODEL:raise ValueError('Parent checkpoint mismatch')
    if file_digest(ROOT/'tokenizer/tokenizer.pkl')!=TOKEN_HASH:raise ValueError('Tokenizer mismatch')
    tokenizer=Tokenizer.from_directory(str(ROOT/'tokenizer'))
    rows={s:read_rows(ROOT/'data'/(s+'.jsonl')) for s in ('train','dev')}
    encoded=ct.examples(rows['train'],'curated',tokenizer);memory=[]
    def make(checkpoint):
        model=train.GPT(train.GPTConfig(**MODEL)).to('mps');model.init_weights();model.float()
        optimizer=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=0.)
        batches=StatefulBatches(encoded,16,config['seed'])
        restore(cpu_tree(checkpoint),model,optimizer,batches,identity,'mps')
        return model,optimizer,batches
    def evaluate(model,group,label):return predict(model,ct.examples(group,'curated',tokenizer),tokenizer,20,memory,label)
    def step(model,optimizer,batches):
        model.train();selected=next(batches);x,y=batch(selected,tokenizer.get_bos_token_id(),'mps')
        optimizer.zero_grad(set_to_none=True);loss=model(x,y)
        if not torch.isfinite(loss):raise ValueError('Nonfinite loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True);optimizer.step()
        torch.mps.synchronize()
        return [e['id'] for e in selected],loss.item(),int((y!=-1).sum().item())
    model,optimizer,batches=make(saved)
    initial=evaluate(model,rows['dev'],'parent_reload')
    if initial!=json.loads((ROOT/'parent_predictions.json').read_text()):raise ValueError('Parent predictions changed')
    atomic_json(ROOT/'initial_predictions.json',initial)
    # Evaluation cannot shift the continuation RNG or batch boundary.
    restore(cpu_tree(saved),model,optimizer,batches,identity,'mps')
    restored=capture(model,optimizer,batches,identity,2000,saved['supervised_tokens'],'mps')
    if any(not equal_tree(restored[k],saved[k]) for k in restored):raise ValueError('Full restoration differs')
    del restored
    memory.append(clear_phase_cache('after_restore_verification'))
    if config['smoke']:
        a1=step(model,optimizer,batches);a2=step(model,optimizer,batches)
        uninterrupted=capture(model,optimizer,batches,identity,2002,saved['supervised_tokens']+a1[2]+a2[2],'mps')
        del model,optimizer,batches
        memory.append(clear_phase_cache('after_uninterrupted_branch'))
        model,optimizer,batches=make(saved);b1=step(model,optimizer,batches)
        midway=capture(model,optimizer,batches,identity,2001,saved['supervised_tokens']+b1[2],'mps')
        atomic_checkpoint(ROOT/'midway.pt',midway);del midway,model,optimizer,batches
        midway=torch.load(ROOT/'midway.pt',map_location='cpu',weights_only=True)
        model,optimizer,batches=make(midway);b2=step(model,optimizer,batches)
        split=capture(model,optimizer,batches,identity,2002,midway['supervised_tokens']+b2[2],'mps')
        atomic_checkpoint(ROOT/'uninterrupted.pt',uninterrupted)
        atomic_checkpoint(ROOT/'split.pt',split)
        matches={k:equal_tree(uninterrupted[k],split[k]) for k in uninterrupted}
        batch_matches=all(a[0]==b[0] and a[2]==b[2] and abs(a[1]-b[1])<=1e-7 for a,b in ((a1,b1),(a2,b2)))
        numerical=(close_tree(uninterrupted['model_state_dict'],split['model_state_dict'],1e-6) and
                   close_tree(uninterrupted['optimizer_state_dict'],split['optimizer_state_dict'],1e-7))
        comparison=dict(batch_loss_matches=batch_matches,state_exact_matches=matches,
            model_max_abs_difference=max_tensor_difference(uninterrupted['model_state_dict'],split['model_state_dict']),
            optimizer_max_abs_difference=max_tensor_difference(uninterrupted['optimizer_state_dict'],split['optimizer_state_dict']),
            model_atol=1e-6,optimizer_atol=1e-7,rtol=0,numerical_match=numerical)
        atomic_json(ROOT/'equivalence_comparison.json',comparison)
        if not batch_matches or not numerical or not all(v for k,v in matches.items() if k not in ('model_state_dict','optimizer_state_dict')):
            raise ValueError('Split continuation differs beyond declared tolerances')
        result=dict(config=config,equivalence=True,equivalence_comparison=comparison,parent_predictions_match=True,restored_all_state=True,
                    compared=['batch_ids','losses','model','Adam','batch_cursor','CPU/MPS/Python_RNG'],steps=2002,final_test_read=False)
        atomic_checkpoint(ROOT/'equivalence_checkpoint.pt',split)
        del model,optimizer,batches,midway,split,uninterrupted,saved
    else:
        start_steps=saved['steps'];start_tokens=saved['supervised_tokens'];steps=start_steps;tokens=start_tokens
        initial_weights={k:v.clone() for k,v in saved['model_state_dict'].items()};del saved
        losses=[];first_ids=None;torch.mps.synchronize();start=time.monotonic()
        while steps<5000 and time.monotonic()-start<240:
            ids,loss,count=step(model,optimizer,batches)
            if first_ids is None:first_ids=ids
            steps+=1;tokens+=count;losses.append(loss)
            if steps%500==0:print(json.dumps(dict(step=steps,loss=loss,seconds=time.monotonic()-start)),flush=True)
        elapsed=time.monotonic()-start
        optimizer.zero_grad(set_to_none=True)
        checkpoint=capture(model,optimizer,batches,identity,steps,tokens,'mps');checkpoint['model_config']=MODEL
        atomic_checkpoint(ROOT/'training_checkpoint.pt',checkpoint)
        changed=any(not torch.equal(initial_weights[k],v) for k,v in checkpoint['model_state_dict'].items())
        if not changed:raise ValueError('No parameter changes')
        del checkpoint,initial_weights,optimizer,batches
        memory.append(clear_phase_cache('after_training'))
        pred=evaluate(model,rows['dev'],'development');tpred=evaluate(model,rows['train'],'training')
        checkpoint=torch.load(ROOT/'training_checkpoint.pt',map_location='cpu',weights_only=True)
        model.load_state_dict(checkpoint['model_state_dict']);del checkpoint
        if evaluate(model,rows['dev'],'final_reload')!=pred:raise ValueError('Final full reload differs')
        scores=ct.score(rows['dev'],pred);tscores=ct.score(rows['train'],tpred)
        gates={c:s['accuracy']>=.95 and s['pair_accuracy']>=.9 for c,s in scores.items() if c!='overall'}
        gates['training']=tscores['overall']['accuracy']>=.95
        atomic_json(ROOT/'predictions.json',pred);atomic_json(ROOT/'train_predictions.json',tpred)
        result=dict(config=config,steps_start=start_steps,steps=steps,updates=steps-start_steps,training_seconds=elapsed,
            supervised_tokens=tokens,additional_target_tokens=tokens-start_tokens,first_batch_ids=first_ids,
            parent_predictions_match=True,restored_all_state=True,full_final_reload_match=True,weights_changed=changed,
            scores=scores,training_scores=tscores,gates=gates,passed=all(gates.values()),losses=losses,final_test_read=False)
        del model
    memory.append(clear_phase_cache('after_model_release'));result['memory']=memory
    atomic_json(ROOT/'result.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('memory','losses','first_batch_ids')}),flush=True)


def launch(seed,smoke):
    from scripts.run_reconstructed import supervise
    parent=ROOT/'runs'/PARENTS[seed];meta,pc=verify_parent(parent,seed)
    run=ROOT/'runs'/('curated-continuation-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    # Use the parent's exact source/data/runtime manifests; only add this adapter.
    for name in meta['files_sha256']:
        if name=='config.json':continue
        target=run/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(parent/name,target)
    shutil.copy2(parent/'config.json',run/'parent_config.json')
    shutil.copy2(parent/'training_checkpoint.pt',run/'resume.pt');shutil.copy2(parent/'predictions.json',run/'parent_predictions.json')
    shutil.copy2(ROOT/'scripts/continue_curated_tracking.py',run/'scripts/continue_curated_tracking.py')
    shutil.copy2(ROOT/'docs/CURATED_CONTINUATION.md',run/'docs/CURATED_CONTINUATION.md')
    config=dict(seed=seed,smoke=smoke,total_steps=2002 if smoke else 5000,training_seconds=240)
    atomic_json(run/'config.json',config)
    record=dict(status='running',parent=parent.name,parent_run_sha256=file_digest(parent/'run.json'),
        config=config,files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
    atomic_json(run/'run.json',record);print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/continue_curated_tracking.py'),'--worker'],run,run/'run.log',840)
    record.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        names=['result.json','initial_predictions.json','midway.pt','equivalence_checkpoint.pt','equivalence_comparison.json','uninterrupted.pt','split.pt'] if smoke else ['result.json','initial_predictions.json','training_checkpoint.pt','predictions.json','train_predictions.json']
        record['outputs_sha256']={n:file_digest(run/n) for n in names}
    verify_parent(parent,seed)
    if file_digest(parent/'run.json')!=record['parent_run_sha256']:raise ValueError('Parent metadata changed')
    atomic_json(run/'run.json',record)
    if code:raise SystemExit(code)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,choices=[42,43],default=42)
    p.add_argument('--smoke',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:worker(json.loads((ROOT/'config.json').read_text()))
    elif a.check:verify_parent(ROOT/'runs'/PARENTS[a.seed],a.seed);print('Parent hashes/config verified')
    else:launch(a.seed,a.smoke)
