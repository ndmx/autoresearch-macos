"""Fresh paired-size prose training with equal tokens and bounded workers."""
import argparse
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
from run_support import atomic_json,atomic_checkpoint,file_digest
from scripts.run_language_comparison import digest_state,schedule


def worker(a):
    import torch
    import train
    from prepare import Tokenizer
    from prose_scale import model_config
    from prose_eval import evaluate
    from document_data import load_pools,weighted_records,packed_batches
    train.device_type='mps';torch.set_num_threads(4);torch.manual_seed(a.seed)
    run=Path(a.worker);meta=json.loads((run/'run.json').read_text());base=Path(meta['project_root']);out=run/f'{a.arm}-{a.seed}';out.mkdir();spec=meta['config'];cfg=json.loads((ROOT/'experiment.json').read_text())['train']
    tok=Tokenizer.from_directory(str(base/'data/reconstructed-v1/cache/tokenizer'))
    with torch.device('meta'):model=train.GPT(model_config(a.arm))
    model.to_empty(device='mps');model.init_weights();initial=digest_state(model);parameters=sum(p.numel() for p in model.parameters())
    assert parameters==({'small':8061128,'large':19661000}[a.arm])
    optimizer=model.setup_optimizer(unembedding_lr=cfg['UNEMBEDDING_LR'],embedding_lr=cfg['EMBEDDING_LR'],matrix_lr=cfg['MATRIX_LR'],weight_decay=cfg['WEIGHT_DECAY'],adam_betas=tuple(cfg['ADAM_BETAS']),scalar_lr=cfg['SCALAR_LR'],muon_beta2=cfg['MUON_BETA2'],muon_ns_steps=cfg['MUON_NS_STEPS'])
    pools,_=load_pools(base/'data/prose-scale-v1','train');index={id(v):i for i,v in enumerate(pools['stories'])};seen=set();emitted=0
    def records():
        nonlocal emitted
        for group,v in weighted_records(pools,{'stories':1},a.seed):seen.add(index[id(v)]);emitted+=len(v);yield group,v
    loader=packed_batches(records(),spec['batch_size'],spec['context']);steps=16 if meta['smoke'] else spec['steps'];milestones={steps} if meta['smoke'] else set(spec['milestones']);h=hashlib.sha256();memory=[];seconds=0.;model.train()
    def sample(phase):
        torch.mps.synchronize();memory.append(dict(phase=phase,tensors=torch.mps.current_allocated_memory(),driver=torch.mps.driver_allocated_memory()))
    sample('initial')
    for step in range(steps):
        if seconds>spec['training_cap_seconds']:raise TimeoutError('Fixed training cap exceeded')
        torch.mps.synchronize();started=time.monotonic();x,y=next(loader);h.update(x.tobytes());h.update(y.tobytes())
        tx=torch.tensor(x,device='mps');ty=torch.tensor(y,device='mps');loss=model(tx,ty);value=loss.item();assert math.isfinite(value) and value<100
        loss.backward();lr,momentum,wd=schedule(step,steps)
        for group in optimizer.param_groups:
            group['lr']=group['initial_lr']*lr
            if group['kind']=='muon':group.update(momentum=momentum,weight_decay=wd)
        optimizer.step();model.zero_grad(set_to_none=True);del loss,tx,ty
        sample('step'+str(step+1));seconds+=time.monotonic()-started
        event=dict(step=step+1,tokens=(step+1)*8192,loss=value,training_seconds=seconds,memory=memory[-1])
        with (out/'metrics.jsonl').open('a') as f:f.write(json.dumps(event)+'\n')
        if step%128==0 or step+1 in milestones:print(a.arm,a.seed,event,flush=True)
        if step+1 in milestones:
            n=step+1;final=digest_state(model)
            atomic_checkpoint(out/f'checkpoint-{n}.pt',dict(model_state_dict=model.state_dict(),optimizer_state_dict=optimizer.state_dict(),model_config=asdict(model.config),steps=n,tokens=n*8192,seed=a.seed,parameters=parameters,initial_hash=initial,final_hash=final,input_stream_sha256=h.hexdigest(),cpu_rng=torch.get_rng_state(),mps_rng=torch.mps.get_rng_state()))
            gc.collect();torch.mps.empty_cache();evaluation=evaluate(model,tok,base,spec,stories=n==steps,smoke=meta['smoke']);evaluation.update(step=n,tokens=n*8192,training_seconds=seconds,initial_hash=initial,final_hash=final,input_stream_sha256=h.hexdigest(),unique_emitted_records_including_buffer=len(seen),emitted_tokens_including_buffer=emitted)
            atomic_json(out/f'evaluation-{n}.json',evaluation);print('EVAL',a.arm,a.seed,n,evaluation['losses'],flush=True);model.train();gc.collect();torch.mps.empty_cache()
    del optimizer,model,group;gc.collect();torch.mps.empty_cache();sample('released')
    atomic_json(out/'result.json',dict(arm=a.arm,seed=a.seed,parameters=parameters,steps=steps,tokens=steps*8192,initial_hash=initial,final_hash=final,input_stream_sha256=h.hexdigest(),training_seconds=seconds,memory=memory))


def main():
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--worker');p.add_argument('--arm');p.add_argument('--seed',type=int);a=p.parse_args()
    if a.worker:return worker(a)
    from scripts.run_reconstructed import supervise
    spec=json.loads((ROOT/'experiments/prose-scale-v1.json').read_text());inputs={}
    for name in ('prose-scale-v1','story-scale-v1','small-language-curriculum-v1'):
        path=ROOT/'data'/name;m=json.loads((path/'manifest.json').read_text())
        for n,h in m['files_sha256'].items():assert file_digest(path/n)==h,n;inputs[str(path/n)]=h
        inputs[str(path/'manifest.json')]=file_digest(path/'manifest.json')
    check=ROOT/'docs/records/prose-scale-data-verification.json';assert json.loads(check.read_text())['manifest_sha256']==file_digest(ROOT/'data/prose-scale-v1/manifest.json');inputs[str(check)]=file_digest(check)
    review=ROOT/'docs/records/prose-scale-editorial-review.json';assert json.loads(review.read_text())['review']=='complete';inputs[str(review)]=file_digest(review)
    token=ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl';assert file_digest(token)==m['tokenizer_sha256'];inputs[str(token)]=file_digest(token)
    run=ROOT/'runs'/('prose-scale-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);source=run/'source';(source/'scripts').mkdir(parents=True)
    for f in ROOT.glob('*.py'):shutil.copy2(f,source/f.name)
    for n in ('run_prose_scale.py','run_language_comparison.py','run_reconstructed.py','build_small_language_curriculum.py'):shutil.copy2(ROOT/'scripts'/n,source/'scripts'/n)
    for n in ('experiment.json','pyproject.toml','uv.lock'):shutil.copy2(ROOT/n,source/n)
    shutil.copy2(ROOT/'docs/PROSE_SCALE.md',source/'protocol.md');shutil.copy2(ROOT/'experiments/prose-scale-v1.json',source/'prose-config.json')
    meta=dict(status='running',smoke=a.smoke,project_root=str(ROOT),config=spec,inputs_sha256=inputs,source_sha256={str(f.relative_to(run)):file_digest(f) for f in source.rglob('*') if f.is_file()},platform=platform.platform(),packages={n:importlib.metadata.version(n) for n in ('torch','numpy','tiktoken')},runs=[])
    atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    try:
        for seed in ([42] if a.smoke else spec['seeds']):
            for arm in ('small','large'):
                code,stopped,timed=supervise([sys.executable,'-u',str(source/'scripts/run_prose_scale.py'),'--worker',str(run),'--arm',arm,'--seed',str(seed)],source,run/f'{arm}-{seed}.log',spec['worker_cap_seconds'],env=os.environ.copy());assert not(code or stopped or timed),(code,stopped,timed)
                meta['runs'].append(f'{arm}-{seed}');atomic_json(run/'run.json',meta)
            x=json.loads((run/f'small-{seed}/result.json').read_text());y=json.loads((run/f'large-{seed}/result.json').read_text());assert x['input_stream_sha256']==y['input_stream_sha256'] and x['tokens']==y['tokens']
        for n,h in inputs.items():assert file_digest(n)==h,n
        meta['status']='completed'
    except BaseException as e:meta.update(status='failed',error=repr(e));raise
    finally:
        meta['outputs_sha256']={str(f.relative_to(run)):file_digest(f) for f in run.rglob('*') if f.is_file() and 'source' not in f.relative_to(run).parts and f.name!='run.json'};atomic_json(run/'run.json',meta)
    print('COMPLETED',run,flush=True)

if __name__=='__main__':main()
