"""Paired BF16/FP32 embedding training with same-gradient rounding diagnostics."""
import argparse
from dataclasses import asdict
from datetime import datetime,timezone
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import sys
import time
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,atomic_checkpoint,file_digest


def worker(a):
    import torch
    import train
    from prepare import Tokenizer
    from document_data import load_pools,weighted_records,packed_batches
    from embedding_precision import configure,embeddings,restore,before_audit,after_audit,movement
    from precision_eval import evaluate
    from scripts.run_language_comparison import digest_state
    from story_continuation import tree_digest
    train.device_type='mps';torch.set_num_threads(4)
    run=Path(a.worker);meta=json.loads((run/'run.json').read_text());base=Path(meta['project_root']);out=run/f'{a.arm}-{a.seed}';out.mkdir()
    parent=torch.load(meta['parents'][str(a.seed)]['checkpoint'],map_location='cpu',weights_only=False)
    with torch.device('meta'):model=train.GPT(train.GPTConfig(**parent['model_config']))
    model.to_empty(device='mps');model.init_weights();model.load_state_dict(parent['model_state_dict'])
    assert digest_state(model)==parent['final_hash']
    numerical_start=tree_digest({k:v.float() for k,v in parent['model_state_dict'].items()})
    configure(model,a.arm);assert tree_digest({k:v.float() for k,v in model.state_dict().items()})==numerical_start
    cfg=json.loads((ROOT/'experiment.json').read_text())['train']
    optimizer=model.setup_optimizer(unembedding_lr=cfg['UNEMBEDDING_LR'],embedding_lr=cfg['EMBEDDING_LR'],matrix_lr=cfg['MATRIX_LR'],weight_decay=cfg['WEIGHT_DECAY'],adam_betas=tuple(cfg['ADAM_BETAS']),scalar_lr=cfg['SCALAR_LR'],muon_beta2=cfg['MUON_BETA2'],muon_ns_steps=cfg['MUON_NS_STEPS'])
    restore(optimizer,parent['optimizer_state_dict'])
    for p in embeddings(model).values():
        assert optimizer.state[p]['exp_avg'].dtype==p.dtype==optimizer.state[p]['exp_avg_sq'].dtype
    rng=(parent['cpu_rng'],parent['mps_rng']);old_stream=parent['input_stream_sha256'];del parent;gc.collect()
    for group in optimizer.param_groups:
        group['lr']=group['initial_lr']*.05
        if group['kind']=='muon':group.update(momentum=.95,weight_decay=0.)
    pools,_=load_pools(base/'data/story-scale-v1','train');stream=packed_batches(weighted_records({'stories':pools['stories']},{'stories':1},a.seed),4,2048);h=hashlib.sha256()
    for _ in range(2048):x,y=next(stream);h.update(x.tobytes());h.update(y.tobytes())
    assert h.hexdigest()==old_stream
    tok=Tokenizer.from_directory(str(base/'data/reconstructed-v1/cache/tokenizer'));extra=json.loads((ROOT/'decoding-config.json').read_text())['prompts']
    initial_hash=digest_state(model);memory=[]
    def sample(phase):
        torch.mps.synchronize();memory.append(dict(phase=phase,tensors=torch.mps.current_allocated_memory(),driver=torch.mps.driver_allocated_memory()))
    sample('restored');initial_eval=evaluate(model,tok,base,extra,stories=False,smoke=meta['smoke']);atomic_json(out/'initial-evaluation.json',initial_eval)
    if a.arm=='bf16' and not meta['smoke']:
        old=json.loads(Path(meta['parents'][str(a.seed)]['evaluation']).read_text())
        assert all(abs(v-old['losses'][k])<1e-5 for k,v in initial_eval['losses'].items())
    torch.set_rng_state(rng[0]);torch.mps.set_rng_state(rng[1]);del rng;gc.collect();torch.mps.empty_cache()
    steps=2 if meta['smoke'] else 128
    model.train();seconds=0.;audits={};first_hash=None
    for i in range(1,steps+1):
        if seconds>600:raise TimeoutError('Training cap exceeded')
        torch.mps.synchronize();started=time.monotonic();x,y=next(stream);h.update(x.tobytes());h.update(y.tobytes())
        tx=torch.tensor(x,device='mps');ty=torch.tensor(y,device='mps');loss=model(tx,ty);value=loss.item();assert math.isfinite(value)
        loss.backward();observed=i in (1,32,64,96,steps)
        before={n:p.detach().clone() for n,p in embeddings(model).items()} if observed else None
        shadow=before_audit(model,optimizer) if i==1 else None
        optimizer.step()
        if i==1:audits=after_audit(model,shadow);del shadow;first_hash=digest_state(model)
        moved=movement(model,before) if observed else None;del before
        model.zero_grad(set_to_none=True);del loss,tx,ty;sample('step'+str(i));seconds+=time.monotonic()-started
        event=dict(step=i,total_steps=2048+i,tokens=(2048+i)*8192,loss=value,seconds=seconds,movement=moved)
        with (out/'metrics.jsonl').open('a') as f:f.write(json.dumps(event)+'\n')
        if observed:print(a.arm,a.seed,i,'loss',value,flush=True)
    final_hash=digest_state(model);assert final_hash!=initial_hash
    atomic_checkpoint(out/'checkpoint.pt',dict(model_state_dict=model.state_dict(),optimizer_state_dict=optimizer.state_dict(),model_config=asdict(model.config),embedding_precision=a.arm,steps=2048+steps,tokens=(2048+steps)*8192,input_stream_sha256=h.hexdigest(),final_hash=final_hash,initial_hash=initial_hash))
    gc.collect();torch.mps.empty_cache();sample('before_eval');e=evaluate(model,tok,base,extra,stories=not meta['smoke'],smoke=meta['smoke']);sample('after_eval')
    atomic_json(out/'evaluation.json',e);atomic_json(out/'rounding.json',audits)
    del optimizer,model,group,p;gc.collect();torch.mps.empty_cache();sample('released')
    atomic_json(out/'result.json',dict(precision=a.arm,seed=a.seed,steps=2048+steps,tokens=(2048+steps)*8192,numerical_start=numerical_start,initial_hash=initial_hash,final_hash=final_hash,first_update_hash=first_hash,input_stream_sha256=h.hexdigest(),training_seconds=seconds,memory=memory))
    print('EVAL',a.arm,a.seed,e['losses'],flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--worker');p.add_argument('--arm');p.add_argument('--seed',type=int);a=p.parse_args()
    if a.worker:return worker(a)
    from scripts.run_reconstructed import supervise
    parent=ROOT/'runs/story-continuation-20260925T175635Z-8fc214';pm=json.loads((parent/'run.json').read_text());assert pm['status']=='completed'
    inputs=dict(pm['inputs_sha256'])
    for mapping,base in ((pm['inputs_sha256'],Path('/')),(pm['source_sha256'],parent),(pm['outputs_sha256'],parent)):
        for n,h in mapping.items():assert file_digest(base/n)==h,n
    parents={str(s):dict(checkpoint=str(parent/f'large-{s}/checkpoint-1024.pt'),evaluation=str(parent/f'large-{s}/evaluation-1024.json')) for s in (42,43)}
    for v in parents.values():
        for f in v.values():inputs[f]=file_digest(f)
    run=ROOT/'runs'/('embedding-precision-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);source=run/'source';(source/'scripts').mkdir(parents=True)
    for f in ROOT.glob('*.py'):shutil.copy2(f,source/f.name)
    for n in ('run_embedding_precision.py','run_language_comparison.py','run_reconstructed.py'):shutil.copy2(ROOT/'scripts'/n,source/'scripts'/n)
    for n in ('experiment.json','pyproject.toml','uv.lock'):shutil.copy2(ROOT/n,source/n)
    shutil.copy2(ROOT/'experiments/story-decoding-v1.json',source/'decoding-config.json');shutil.copy2(ROOT/'docs/EMBEDDING_PRECISION.md',source/'protocol.md')
    meta=dict(status='running',smoke=a.smoke,project_root=str(ROOT),parents=parents,inputs_sha256=inputs,source_sha256={str(f.relative_to(run)):file_digest(f) for f in source.rglob('*') if f.is_file()},runs=[])
    atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    try:
        for seed in ([42] if a.smoke else [42,43]):
            for arm in ('bf16','fp32'):
                code,stop,timeout=supervise([sys.executable,'-u',str(source/'scripts/run_embedding_precision.py'),'--worker',str(run),'--arm',arm,'--seed',str(seed)],source,run/f'{arm}-{seed}.log',900,env=os.environ.copy())
                assert not(code or stop or timeout),(code,stop,timeout)
                meta['runs'].append(f'{arm}-{seed}');atomic_json(run/'run.json',meta)
            x=json.loads((run/f'bf16-{seed}/result.json').read_text());y=json.loads((run/f'fp32-{seed}/result.json').read_text());assert x['numerical_start']==y['numerical_start'] and x['input_stream_sha256']==y['input_stream_sha256']
        for n,h in inputs.items():assert file_digest(n)==h,n
        meta['status']='completed'
    except BaseException as e:meta.update(status='failed',error=repr(e));raise
    finally:
        meta['outputs_sha256']={str(f.relative_to(run)):file_digest(f) for f in run.rglob('*') if f.is_file() and 'source' not in f.relative_to(run).parts and f.name!='run.json'};atomic_json(run/'run.json',meta)
    print('COMPLETED',run,flush=True)

if __name__=='__main__':main()
