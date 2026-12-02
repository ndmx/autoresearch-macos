"""Bounded, two-seed supervised curriculum comparison; sequential MPS workers."""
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
    from short_continuations import batches
    from short_continuation_eval import evaluate
    from scripts.run_language_comparison import digest_state
    train.device_type='mps';torch.set_num_threads(4);torch.manual_seed(a.seed)
    run=Path(a.worker);meta=json.loads((run/'run.json').read_text());base=Path(meta['project_root']);out=run/f'{a.arm}-{a.seed}';out.mkdir()
    parent=torch.load(meta['parents'][str(a.seed)],map_location='cpu',weights_only=False)
    with torch.device('meta'):model=train.GPT(train.GPTConfig(**parent['model_config']))
    model.to_empty(device='mps');model.init_weights();model.load_state_dict(parent['model_state_dict'])
    initial=digest_state(model);assert initial==parent['final_hash'];assert model.transformer.wte.weight.dtype==torch.bfloat16;del parent
    tok=Tokenizer.from_directory(str(base/'data/reconstructed-v1/cache/tokenizer'))
    if a.arm=='control':atomic_json(out/'parent-evaluation.json',evaluate(model,tok,base,meta['smoke']))
    cfg=json.loads((ROOT/'experiment.json').read_text())['train'];opt=model.setup_optimizer(unembedding_lr=cfg['UNEMBEDDING_LR'],embedding_lr=cfg['EMBEDDING_LR'],matrix_lr=cfg['MATRIX_LR'],weight_decay=cfg['WEIGHT_DECAY'],adam_betas=tuple(cfg['ADAM_BETAS']),scalar_lr=cfg['SCALAR_LR'],muon_beta2=cfg['MUON_BETA2'],muon_ns_steps=cfg['MUON_NS_STEPS'])
    for g in opt.param_groups:
        g['lr']=g['initial_lr']*.1
        if g['kind']=='muon':g.update(momentum=.95,weight_decay=0.)
    rows=[json.loads(l) for l in (base/'data/short-continuations-v1/train.jsonl').open()];loader=batches(base,rows,tok,a.seed,a.arm)
    torch.manual_seed(a.seed+4000);torch.mps.manual_seed(a.seed+4000);model.train();h=hashlib.sha256();shared=hashlib.sha256();counts=0;memory=[];steps=2 if meta['smoke'] else 128
    def sample(phase):
        torch.mps.synchronize();memory.append(dict(phase=phase,tensors=torch.mps.current_allocated_memory(),driver=torch.mps.driver_allocated_memory()))
    sample('start');started=time.monotonic()
    for i in range(steps):
        if time.monotonic()-started>600:raise TimeoutError('Fixed training cap')
        nx,ny,nm=next(loader)
        for v in (nx,ny,nm):h.update(v.tobytes())
        shared.update(nx[:2].tobytes());shared.update(ny[:2].tobytes());counts+=int(nm.sum())
        x=torch.tensor(nx,device='mps');y=torch.tensor(ny,device='mps');mask=torch.tensor(nm,device='mps')
        losses=model(x,y,reduction='none').reshape_as(y)
        loss=losses.mean() if a.arm=='control' else .5*losses[:2].mean()+.5*losses[2:][mask[2:]].mean()
        value=loss.item();assert math.isfinite(value);loss.backward();opt.step();model.zero_grad(set_to_none=True)
        del x,y,mask,losses,loss
        event=dict(step=i+1,loss=value,input_tokens=(i+1)*8192,supervised_tokens=counts,seconds=time.monotonic()-started)
        with (out/'metrics.jsonl').open('a') as f:f.write(json.dumps(event)+'\n')
        if i in (0,31,63,95,steps-1):sample('step'+str(i+1));print(a.arm,a.seed,event,flush=True)
    elapsed=time.monotonic()-started;final=digest_state(model);assert final!=initial
    assert {s['step'] for s in opt.state.values() if 'step' in s}=={steps}
    atomic_checkpoint(out/'checkpoint.pt',dict(model_state_dict=model.state_dict(),optimizer_state_dict=opt.state_dict(),model_config=asdict(model.config),steps=steps,parent_steps=2048,total_steps=2048+steps,input_tokens=steps*8192,supervised_tokens=counts,initial_hash=initial,final_hash=final,input_mask_sha256=h.hexdigest(),shared_broad_sha256=shared.hexdigest(),embedding_precision='bf16'))
    del opt,g,loader;gc.collect();torch.mps.empty_cache();evaluation=evaluate(model,tok,base,meta['smoke']);atomic_json(out/'evaluation.json',evaluation)
    sample('evaluated');del model;gc.collect();torch.mps.empty_cache();sample('released')
    atomic_json(out/'result.json',dict(initial_hash=initial,final_hash=final,input_mask_sha256=h.hexdigest(),shared_broad_sha256=shared.hexdigest(),steps=steps,input_tokens=steps*8192,supervised_tokens=counts,training_seconds=elapsed,memory=memory))
    print('EVALUATED',a.arm,a.seed,evaluation['summary'],flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--worker');p.add_argument('--arm',choices=['control','targeted']);p.add_argument('--seed',type=int);a=p.parse_args()
    if a.worker:return worker(a)
    from scripts.run_reconstructed import supervise
    parent=ROOT/'runs/story-continuation-20260925T175635Z-8fc214';pm=json.loads((parent/'run.json').read_text());assert pm['status']=='completed'
    for mapping,base in ((pm['inputs_sha256'],Path('/')),(pm['source_sha256'],parent),(pm['outputs_sha256'],parent)):
        for n,h in mapping.items():assert file_digest(base/n)==h,n
    inputs=dict(pm['inputs_sha256']);parents={str(s):str(parent/f'large-{s}/checkpoint-1024.pt') for s in (42,43)}
    for n in parents.values():inputs[n]=file_digest(n)
    manifest=json.loads((ROOT/'data/short-continuations-v1/manifest.json').read_text())
    for n,h in manifest['sha256'].items():assert file_digest(ROOT/'data/short-continuations-v1'/n)==h
    for f in (ROOT/'data/short-continuations-v1').iterdir():inputs[str(f)]=file_digest(f)
    from short_continuations import build
    for split,rows in build().items():
        payload=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows).encode();assert hashlib.sha256(payload).hexdigest()==manifest['sha256'][split+'.jsonl']
    run=ROOT/'runs'/('short-continuations-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);source=run/'source';(source/'scripts').mkdir(parents=True)
    for f in ROOT.glob('*.py'):shutil.copy2(f,source/f.name)
    for n in ('run_short_continuations.py','run_language_comparison.py','run_reconstructed.py'):shutil.copy2(ROOT/'scripts'/n,source/'scripts'/n)
    for n in ('experiment.json','pyproject.toml','uv.lock'):shutil.copy2(ROOT/n,source/n)
    shutil.copy2(ROOT/'docs/SHORT_CONTINUATIONS.md',source/'protocol.md')
    inputs[str(ROOT/'experiments/story-decoding-v1.json')]=file_digest(ROOT/'experiments/story-decoding-v1.json')
    meta=dict(status='running',smoke=a.smoke,project_root=str(ROOT),parents=parents,inputs_sha256=inputs,source_sha256={str(f.relative_to(run)):file_digest(f) for f in source.rglob('*') if f.is_file()},runs=[])
    atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    try:
        for seed in ([42] if a.smoke else [42,43]):
            for arm in ('control','targeted'):
                code,stop,timeout=supervise([sys.executable,'-u',str(source/'scripts/run_short_continuations.py'),'--worker',str(run),'--arm',arm,'--seed',str(seed)],source,run/f'{arm}-{seed}.log',1200,env=os.environ.copy())
                assert not(code or stop or timeout),(code,stop,timeout)
                meta['runs'].append(f'{arm}-{seed}');atomic_json(run/'run.json',meta)
            b=json.loads((run/f'control-{seed}/result.json').read_text());t=json.loads((run/f'targeted-{seed}/result.json').read_text());assert b['initial_hash']==t['initial_hash'] and b['shared_broad_sha256']==t['shared_broad_sha256']
        for n,h in inputs.items():assert file_digest(n)==h,n
        meta['status']='completed'
    except BaseException as e:meta.update(status='failed',error=repr(e));raise
    finally:
        meta['outputs_sha256']={str(f.relative_to(run)):file_digest(f) for f in run.rglob('*') if f.is_file() and 'source' not in f.relative_to(run).parts and f.name!='run.json'};atomic_json(run/'run.json',meta)
    print('COMPLETED',run,flush=True)

if __name__=='__main__':main()
