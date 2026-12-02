"""Paired story-corpus scale runs with frozen2.1M/8.4M checkpoints."""
import argparse
from collections import defaultdict
from dataclasses import asdict
from datetime import datetime,timezone
import gc
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import shutil
import sys
import time
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json,atomic_checkpoint
from scripts.run_language_comparison import digest_state,schedule


def worker(args):
    import torch
    import train
    from prepare import Tokenizer
    from document_data import load_pools,weighted_records,packed_batches
    from story_scale_eval import evaluate
    train.device_type='mps';torch.set_num_threads(4);torch.manual_seed(args.seed)
    run=Path(args.worker);meta=json.loads((run/'run.json').read_text());base=Path(meta['project_root'])
    out=run/f'{args.arm}-{args.seed}';out.mkdir()
    cfg=json.loads((ROOT/'experiment.json').read_text())['train']
    tokenizer=Tokenizer.from_directory(str(base/'data/reconstructed-v1/cache/tokenizer'))
    config=train.GPTConfig(sequence_len=2048,vocab_size=8192,n_layer=4,n_embd=384,n_head=3,n_kv_head=3,window_pattern='SL')
    with torch.device('meta'):model=train.GPT(config)
    model.to_empty(device='mps');model.init_weights();initial_hash=digest_state(model)
    assert sum(p.numel() for p in model.parameters())==19661000
    optimizer=model.setup_optimizer(unembedding_lr=cfg['UNEMBEDDING_LR'],embedding_lr=cfg['EMBEDDING_LR'],matrix_lr=cfg['MATRIX_LR'],weight_decay=cfg['WEIGHT_DECAY'],adam_betas=tuple(cfg['ADAM_BETAS']),scalar_lr=cfg['SCALAR_LR'],muon_beta2=cfg['MUON_BETA2'],muon_ns_steps=cfg['MUON_NS_STEPS'])
    pools,_=load_pools(base/meta['corpora'][args.arm],'train');pools={'stories':pools['stories']}
    record_index={id(r):i for i,r in enumerate(pools['stories'])};seen=set();emitted=0
    def records():
        nonlocal emitted
        for group,record in weighted_records(pools,{'stories':1},args.seed):
            seen.add(record_index[id(record)]);emitted+=len(record);yield group,record
    loader=packed_batches(records(),4,2048)
    steps=2 if meta['smoke'] else 1024;milestones={steps} if meta['smoke'] else {256,1024}
    primary=set(json.loads((ROOT/'arithmetic-evaluation.json').read_text())['primary_arithmetic_task_ids'])
    memory=[];training_seconds=0.;input_hash=hashlib.sha256();checkpoints=[]
    def sample(phase):
        torch.mps.synchronize();m=dict(phase=phase,tensors=torch.mps.current_allocated_memory(),driver=torch.mps.driver_allocated_memory());memory.append(m);return m
    model.train();sample('initial')
    for step in range(steps):
        if training_seconds>1200:raise TimeoutError('Training cap exceeded')
        torch.mps.synchronize();started=time.monotonic()
        x,y=next(loader);input_hash.update(x.tobytes());input_hash.update(y.tobytes())
        tx=torch.tensor(x,device='mps');ty=torch.tensor(y,device='mps');loss=model(tx,ty)
        value=loss.item()
        if not math.isfinite(value) or value>100:raise ValueError('Invalid loss')
        loss.backward();lr,momentum,wd=schedule(step,steps)
        for group in optimizer.param_groups:
            group['lr']=group['initial_lr']*lr
            if group['kind']=='muon':group.update(momentum=momentum,weight_decay=wd)
        optimizer.step();model.zero_grad(set_to_none=True);del loss,tx,ty
        m=sample('step'+str(step+1));training_seconds+=time.monotonic()-started
        event=dict(step=step+1,tokens=(step+1)*8192,loss=value,training_seconds=training_seconds,memory=m)
        with (out/'metrics.jsonl').open('a') as f:f.write(json.dumps(event)+'\n')
        if step%64==0 or step+1 in milestones:print(args.arm,args.seed,json.dumps(event),flush=True)
        if step+1 in milestones:
            n=step+1;final_hash=digest_state(model)
            atomic_checkpoint(out/f'checkpoint-{n}.pt',dict(model_state_dict=model.state_dict(),optimizer_state_dict=optimizer.state_dict(),model_config=asdict(config),steps=n,tokens=n*8192,seed=args.seed,initial_hash=initial_hash,final_hash=final_hash,input_stream_sha256=input_hash.hexdigest(),cpu_rng=torch.get_rng_state(),mps_rng=torch.mps.get_rng_state()))
            gc.collect();torch.mps.empty_cache();sample('before_eval'+str(n))
            evaluation=evaluate(model,tokenizer,base,primary,meta['smoke'],sample)
            evaluation.update(step=n,tokens=n*8192,initial_hash=initial_hash,final_hash=final_hash,input_stream_sha256=input_hash.hexdigest(),training_seconds=training_seconds,unique_emitted_records_including_buffer=len(seen),emitted_tokens_including_buffer=emitted,checkpoint_sha256=file_digest(out/f'checkpoint-{n}.pt'))
            atomic_json(out/f'evaluation-{n}.json',evaluation);checkpoints.append(n)
            print('EVAL',args.arm,args.seed,n,json.dumps(dict(losses=evaluation['losses'],scores=evaluation['scores'])),flush=True)
            model.train();gc.collect();torch.mps.empty_cache()
    del optimizer,model,group;gc.collect();torch.mps.empty_cache();sample('released')
    atomic_json(out/'result.json',dict(arm=args.arm,seed=args.seed,steps=steps,tokens=steps*8192,parameters=19661000,initial_hash=initial_hash,checkpoints=checkpoints,training_seconds=training_seconds,memory=memory))


def main():
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--worker');p.add_argument('--arm');p.add_argument('--seed',type=int);a=p.parse_args()
    if a.worker:return worker(a)
    from scripts.run_reconstructed import supervise
    corpora={'small':'data/small-language-curriculum-v1','large':'data/story-scale-v1'}
    inputs={}
    for relative in corpora.values():
        path=ROOT/relative;m=json.loads((path/'manifest.json').read_text())
        for name,h in m['files_sha256'].items():assert file_digest(path/name)==h,name;inputs[str(path/name)]=h
        inputs[str(path/'manifest.json')]=file_digest(path/'manifest.json')
    assert json.loads((ROOT/'docs/records/story-scale-verification.json').read_text())['verified']
    assert json.loads((ROOT/'docs/records/story-scale-editorial.json').read_text())['review']=='complete'
    for name in ('story-scale-verification.json','story-scale-editorial.json'):inputs[str(ROOT/'docs/records'/name)]=file_digest(ROOT/'docs/records'/name)
    token=ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl'
    assert file_digest(token)==m['tokenizer_sha256'];inputs[str(token)]=file_digest(token)
    run=ROOT/'runs'/('story-scale-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);source=run/'source';(source/'scripts').mkdir(parents=True)
    for f in ROOT.glob('*.py'):shutil.copy2(f,source/f.name)
    for name in ('run_story_scale.py','run_language_comparison.py','run_reconstructed.py'):shutil.copy2(ROOT/'scripts'/name,source/'scripts'/name)
    for name in ('experiment.json','pyproject.toml','uv.lock'):shutil.copy2(ROOT/name,source/name)
    shutil.copy2(ROOT/'docs/STORY_SCALE.md',source/'protocol.md')
    shutil.copy2(ROOT/'docs/records/small-language-arithmetic-evaluation.json',source/'arithmetic-evaluation.json')
    meta=dict(status='running',smoke=a.smoke,project_root=str(ROOT),corpora=corpora,inputs_sha256=inputs,source_sha256={str(p.relative_to(run)):file_digest(p) for p in source.rglob('*') if p.is_file()},platform=platform.platform(),python=sys.version,packages={n:importlib.metadata.version(n) for n in ('torch','numpy','tiktoken')},runs=[])
    atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    try:
        plan=[('large',42)] if a.smoke else [('small',42),('large',42),('small',43),('large',43)]
        for arm,seed in plan:
            code,stopped,timed_out=supervise([sys.executable,'-u',str(source/'scripts/run_story_scale.py'),'--worker',str(run),'--arm',arm,'--seed',str(seed)],source,run/f'{arm}-{seed}.log',1800,env=os.environ.copy())
            if code or stopped or timed_out:raise RuntimeError(f'Failed {arm}/{seed}: {code} {stopped} {timed_out}')
            meta['runs'].append(f'{arm}-{seed}');atomic_json(run/'run.json',meta)
        for name,h in inputs.items():assert file_digest(name)==h,name
        if not a.smoke:
            for seed in (42,43):
                x=json.loads((run/f'small-{seed}/result.json').read_text());y=json.loads((run/f'large-{seed}/result.json').read_text())
                assert x['initial_hash']==y['initial_hash'] and x['tokens']==y['tokens']==8388608
        meta['status']='completed'
    except BaseException as e:meta.update(status='failed',error=repr(e));raise
    finally:
        meta['outputs_sha256']={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file() and 'source' not in p.relative_to(run).parts and p.name!='run.json'}
        atomic_json(run/'run.json',meta)
    print('COMPLETED',run,flush=True)

if __name__=='__main__':main()
