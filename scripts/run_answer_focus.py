"""Matched objective comparison from frozen curated parent weights."""
import argparse
import gc
from collections import defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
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
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import file_digest, atomic_json, atomic_checkpoint

PROMPTS = [
    'Once upon a time, a small fox found a blue box.',
    'Mia lost her red ball in the garden. Her friend offered to help.',
    'The rain stopped, and two children went outside to look for a rainbow.',
    'A little bird wanted to cross the river, but its wing was hurt.',
]


def schedule(step, steps):
    progress = step / max(1, steps - 1)
    return (1.0 if progress < .5 else .05 + .95 * (1 - progress) / .5,
            min(step / 100, 1) * .15 + .8, .02 * (1 - progress))


def first_line(text):
    return text.split('\n', 1)[0].strip()


def score_tasks(rows, outputs, primary_ids):
    groups = defaultdict(list)
    pairs = defaultdict(list)
    details = []
    for r, raw in zip(rows, outputs, strict=True):
        answer = first_line(raw)
        correct = answer == str(r['answer'])
        category = ('arithmetic_primary' if r['id'] in primary_ids else 'arithmetic_exposed') if r['group'] == 'arithmetic' else 'tracking_' + r['category']
        groups[category].append(correct)
        if r['group'] == 'tracking':
            groups['tracking_all'].append(correct)
            pairs[r['problem_group']].append(correct)
        details.append(dict(id=r['id'], category=category, expected=r['answer'], raw=raw, answer=answer, correct=correct))
    assert all(len(v) == 2 for v in pairs.values())
    scores = {k: dict(correct=sum(v), total=len(v), accuracy=sum(v)/len(v)) for k,v in groups.items()}
    scores['tracking_pairs'] = dict(correct=sum(all(v) for v in pairs.values()), total=len(pairs))
    return scores, details


def digest_state(model):
    import torch
    h = hashlib.sha256()
    for name, tensor in model.state_dict().items():
        h.update(name.encode()); h.update(str(tensor.dtype).encode())
        h.update(tensor.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes())
    return h.hexdigest()


def worker(args):
    import torch
    import train
    from train import GPT, GPTConfig
    # Original optimizer reads this module global, normally set by train.main.
    train.device_type = "mps"
    from prepare import Tokenizer
    from document_data import load_pools, weighted_records, packed_batches
    from answer_focus import metadata_pools, decode_batch, objective
    batch = Path(args.worker)
    meta = json.loads((batch/'run.json').read_text())
    base = Path(meta['project_root'])
    out = batch/f'{args.arm}-{args.seed}'
    out.mkdir()
    config = json.loads((ROOT/'experiment.json').read_text())['train']
    torch.manual_seed(args.seed)
    torch.set_num_threads(4)
    device = 'mps'
    tokenizer = Tokenizer.from_directory(str(base/'data/reconstructed-v1/cache/tokenizer'))
    model_config = GPTConfig(sequence_len=2048,vocab_size=8192,n_layer=4,n_embd=384,n_head=3,n_kv_head=3,window_pattern='SL')
    with torch.device('meta'):
        model = GPT(model_config)
    model.to_empty(device=device); model.init_weights()
    parent_path = Path(meta['parents'][str(args.seed)]['checkpoint'])
    parent = torch.load(parent_path, map_location='cpu', weights_only=False)
    model.load_state_dict(parent['model_state_dict'])
    initial_hash = digest_state(model)
    assert initial_hash == meta['parents'][str(args.seed)]['final_hash']
    del parent
    assert sum(p.numel() for p in model.parameters()) == 19661000
    optimizer = model.setup_optimizer(unembedding_lr=config['UNEMBEDDING_LR'],embedding_lr=config['EMBEDDING_LR'],matrix_lr=config['MATRIX_LR'],weight_decay=config['WEIGHT_DECAY'],adam_betas=tuple(config['ADAM_BETAS']),scalar_lr=config['SCALAR_LR'],muon_beta2=config['MUON_BETA2'],muon_ns_steps=config['MUON_NS_STEPS'])
    corpus = base / meta['corpora']['curated']
    pools, weights = metadata_pools(corpus, tokenizer)
    emitted = defaultdict(int)
    def records():
        for group, record in weighted_records(pools, weights, args.seed+1000):
            emitted[group] += len(record)
            yield group, record
    loader = packed_batches(records(), 4, 2048)
    steps = 2 if meta['smoke'] else 128
    input_hash = hashlib.sha256(); mask_hash = hashlib.sha256()
    counts = dict(targets=[0,0,0],eligible=[0,0,0],supervised=[0,0,0])
    memory = []
    def sample(phase):
        torch.mps.synchronize()
        m = dict(phase=phase,tensors=torch.mps.current_allocated_memory(),driver=torch.mps.driver_allocated_memory())
        memory.append(m)
        return m
    sample('initial')
    started = time.monotonic(); model.train()
    for step in range(steps):
        if time.monotonic() - started > 600:
            raise TimeoutError('Training cap exceeded; unmatched run is not accepted')
        nx, ny, domains, selected = decode_batch(*next(loader), tokenizer.get_bos_token_id())
        input_hash.update(nx.tobytes()); input_hash.update(ny.tobytes())
        mask_hash.update(domains.tobytes()); mask_hash.update(selected.tobytes())
        for k in range(3):
            counts['targets'][k] += int((domains==k).sum())
            counts['eligible'][k] += int(((domains==k)&selected).sum())
            counts['supervised'][k] += int(((domains==k)&(selected if args.arm=='focus' else True)).sum())
        x = torch.tensor(nx,device=device); y = torch.tensor(ny,device=device)
        tg = torch.tensor(domains,device=device); tm = torch.tensor(selected,device=device)
        token_losses = model(x,y,reduction='none').reshape_as(y)
        loss = objective(token_losses,tg,tm,args.arm)
        value = loss.item()
        if not math.isfinite(value) or value > 100: raise ValueError('Invalid loss')
        loss.backward()
        lr, momentum, wd = schedule(step, steps)
        for group in optimizer.param_groups:
            group['lr'] = group['initial_lr'] * .1 * lr
            if group['kind'] == 'muon': group.update(momentum=momentum,weight_decay=wd)
        optimizer.step(); model.zero_grad(set_to_none=True)
        del loss, x, y, token_losses, tg, tm
        mem = sample(f'step{step+1}')
        event = dict(step=step+1,loss=value,tokens=(step+1)*8192,seconds=time.monotonic()-started,memory=mem)
        with (out/'metrics.jsonl').open('a') as f: f.write(json.dumps(event)+'\n')
        if step % 32 == 0 or step == steps-1: print(args.arm,args.seed,json.dumps(event),flush=True)
    training_seconds = time.monotonic()-started
    final_hash = digest_state(model)
    atomic_checkpoint(out/'training_checkpoint.pt',dict(model_state_dict=model.state_dict(),optimizer_state_dict=optimizer.state_dict(),model_config=asdict(model_config),steps=steps,tokens=steps*8192,parent_steps=256,total_steps=256+steps,total_tokens=2097152+steps*8192,objective=args.arm,input_stream_sha256=input_hash.hexdigest(),mask_stream_sha256=mask_hash.hexdigest(),counts=counts,seed=args.seed,cpu_rng=torch.get_rng_state(),mps_rng=torch.mps.get_rng_state(),initial_hash=initial_hash,final_hash=final_hash))
    del optimizer, loader, pools, group
    gc.collect()
    torch.mps.empty_cache(); sample('before_evaluation'); model.eval()
    loss_scores = {}
    with torch.inference_mode():
        for arm, relative in meta['corpora'].items():
            valpools, _ = load_pools(base/relative, 'validation')
            for group, pool in valpools.items():
                stream = packed_batches(weighted_records({group:pool},{group:1},0),1,512)
                losses = []
                for _ in range(1 if meta['smoke'] else 4):
                    nx,ny=next(stream)
                    losses.append(model(torch.tensor(nx,device=device),torch.tensor(ny,device=device)).item())
                loss_scores[arm+'/'+group]=sum(losses)/len(losses)
                torch.mps.empty_cache(); sample('loss_'+arm+'_'+group)
    def generate(prompts, limit, stop_newline):
        results = []
        with torch.inference_mode():
            for start in range(0,len(prompts),8):
                sequences = [tokenizer.encode(p,prepend=tokenizer.get_bos_token_id()) for p in prompts[start:start+8]]
                generated = [[] for _ in sequences]; done=[False]*len(sequences)
                for _ in range(limit):
                    lengths=[len(s) for s in sequences]
                    ids=torch.full((len(sequences),max(lengths)),tokenizer.get_bos_token_id(),dtype=torch.long,device=device)
                    for i,s in enumerate(sequences): ids[i,:len(s)]=torch.tensor(s,device=device)
                    logits=model(ids)
                    next_ids=logits[torch.arange(len(sequences),device=device),torch.tensor(lengths,device=device)-1].argmax(-1).tolist()
                    del logits,ids
                    for i,token in enumerate(next_ids):
                        if done[i]: continue
                        if token in (tokenizer.get_bos_token_id(),1): done[i]=True; continue
                        generated[i].append(token); sequences[i].append(token)
                        if stop_newline and '\n' in tokenizer.decode(generated[i]): done[i]=True
                    if all(done): break
                results.extend(tokenizer.decode(g) for g in generated)
                torch.mps.empty_cache(); sample('generation_batch')
        return results
    scores={}; details=[]; stories=[]
    if not meta['smoke']:
        rows=[json.loads(l) for l in (base/'data/small-language-curriculum-v1/validation.jsonl').read_text().splitlines()]
        rows=[r for r in rows if r['group']!='stories']
        prompts=[r['text'].rsplit('Answer:',1)[0]+'Answer:' for r in rows]
        primary=set(json.loads((ROOT/'arithmetic-evaluation.json').read_text())['primary_arithmetic_task_ids'])
        scores,details=score_tasks(rows,generate(prompts,16,True),primary)
        stories=[dict(prompt=p,completion=c) for p,c in zip(PROMPTS,generate(PROMPTS,64,False))]
    else:
        stories=[dict(prompt=PROMPTS[0],completion=generate(PROMPTS[:1],8,False)[0])]
    atomic_json(out/'predictions.json',details); atomic_json(out/'stories.json',stories)
    del model
    gc.collect()
    torch.mps.empty_cache(); sample('model_released')
    result=dict(arm=args.arm,seed=args.seed,steps=steps,tokens=steps*8192,parameters=19661000,parent_steps=256,total_steps=256+steps,total_tokens=2097152+steps*8192,input_stream_sha256=input_hash.hexdigest(),mask_stream_sha256=mask_hash.hexdigest(),counts=counts,initial_hash=initial_hash,final_hash=final_hash,training_seconds=training_seconds,emitted_tokens_including_buffer=dict(emitted),losses=loss_scores,scores=scores,memory=memory,checkpoint_sha256=file_digest(out/'training_checkpoint.pt'))
    atomic_json(out/'result.json',result)
    print('RESULT',args.arm,args.seed,json.dumps(dict(losses=loss_scores,scores=scores)),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');parser.add_argument('--worker');parser.add_argument('--arm');parser.add_argument('--seed',type=int)
    args=parser.parse_args()
    if args.worker: return worker(args)
    from scripts.run_reconstructed import verify_corpus,supervise
    parent_run=ROOT/'runs/language-comparison-20260925T160315Z-103d8a'
    parent_meta=json.loads((parent_run/'run.json').read_text())
    assert parent_meta['status']=='completed'
    for collection,base in ((parent_meta['source_sha256'],parent_run),(parent_meta['outputs_sha256'],parent_run),(parent_meta['inputs_sha256'],Path('/'))):
        for name,h in collection.items():assert file_digest(base/name)==h,name
    for name in ('train.py','experiment.json','prepare.py'):
        assert file_digest(ROOT/name)==file_digest(parent_run/'source'/name),name
    parents={}
    for seed in (42,43):
        path=parent_run/f'curated-{seed}'
        parents[str(seed)]=dict(checkpoint=str(path/'training_checkpoint.pt'),final_hash=json.loads((path/'result.json').read_text())['final_hash'])
    corpora={'old':'data/mixed-v2','curated':'data/small-language-curriculum-v1'}
    verify_corpus(ROOT/corpora['old'])
    curated=json.loads((ROOT/corpora['curated']/'manifest.json').read_text())
    for name,h in curated['files_sha256'].items():
        assert file_digest(ROOT/corpora['curated']/name)==h, name
    assert file_digest(ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl')==curated['tokenizer_sha256']
    oldmeta=json.loads((ROOT/corpora['old']/'manifest.json').read_text())
    assert oldmeta['frozen_tokenizer_sha256']['tokenizer.pkl']==curated['tokenizer_sha256']
    run=ROOT/'runs'/('answer-focus-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6])
    source=run/'source';source.mkdir(parents=True);(source/'scripts').mkdir()
    for p in ROOT.glob('*.py'):shutil.copy2(p,source/p.name)
    for name in ('run_answer_focus.py','run_reconstructed.py'):shutil.copy2(ROOT/'scripts'/name,source/'scripts'/name)
    for name in ('experiment.json','pyproject.toml','uv.lock'):shutil.copy2(ROOT/name,source/name)
    shutil.copy2(ROOT/'docs/records/small-language-arithmetic-evaluation.json',source/'arithmetic-evaluation.json')
    shutil.copy2(ROOT/'docs/ANSWER_FOCUS.md',source/'protocol.md')
    shutil.copy2(ROOT/'docs/records/small-language-training-review.json',source/'editorial-review.json')
    inputs={str(parent_run/'run.json'):file_digest(parent_run/'run.json')}
    for p in parents.values():inputs[p['checkpoint']]=file_digest(p['checkpoint'])
    for relative in corpora.values():
        path=ROOT/relative; m=json.loads((path/'manifest.json').read_text())
        names=set(m.get('files_sha256',{}))|set(m.get('assets_sha256',{}))|{'manifest.json'}
        names|={v['file'] for v in m.get('outputs',{}).values()}
        for name in names:inputs[str(path/name)]=file_digest(path/name)
    inputs[str(ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl')]=curated['tokenizer_sha256']
    meta=dict(status='running',parents=parents,smoke=args.smoke,project_root=str(ROOT),corpora=corpora,inputs_sha256=inputs,source_sha256={str(p.relative_to(run)):file_digest(p) for p in source.rglob('*') if p.is_file()},platform=platform.platform(),python=sys.version,packages={n:importlib.metadata.version(n) for n in ('torch','numpy','tiktoken')},prediction='No response recorded at snapshot creation; see session record if later supplied',runs=[])
    atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    try:
        plan=[('full',42),('focus',42)] if args.smoke else [('full',42),('focus',42),('full',43),('focus',43)]
        for arm,seed in plan:
            code,stopped,timed_out=supervise([sys.executable,'-u',str(source/'scripts/run_answer_focus.py'),'--worker',str(run),'--arm',arm,'--seed',str(seed)],source,run/f'{arm}-{seed}.log',900,env=os.environ.copy())
            if code or stopped or timed_out:raise RuntimeError(f'Worker failed {arm}/{seed}: {code}, stopped={stopped}, timeout={timed_out}')
            meta['runs'].append(f'{arm}-{seed}');atomic_json(run/'run.json',meta)
        for path,h in inputs.items():assert file_digest(path)==h,path
        if not args.smoke:
            for seed in (42,43):
                a=json.loads((run/f'full-{seed}/result.json').read_text());b=json.loads((run/f'focus-{seed}/result.json').read_text())
                assert a['initial_hash']==b['initial_hash']==parents[str(seed)]['final_hash']
                assert a['tokens']==b['tokens']==1048576
                assert a['input_stream_sha256']==b['input_stream_sha256']
                assert a['mask_stream_sha256']==b['mask_stream_sha256']
        meta['status']='completed'
    except BaseException as e:
        meta.update(status='failed',error=repr(e));raise
    finally:
        meta['outputs_sha256']={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file() and 'source' not in p.relative_to(run).parts and p.name!='run.json'}
        atomic_json(run/'run.json',meta)
    print('COMPLETED',run,flush=True)

if __name__=='__main__':main()
