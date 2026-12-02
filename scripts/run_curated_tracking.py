"""Fixed-budget three-arm pilot; fresh GPTs and an immutable frozen tracker."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import time
import uuid
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import atomic_json, atomic_checkpoint, file_digest, config_digest
import curated_tracking as ct

PARENT = 'runs/entity-tracker-20260925T125828Z-7c657a'
TOKENIZER = 'data/reconstructed-v1/cache/tokenizer'
TOKEN_HASH = 'c614ed84b7406499091873c0a5fe01f4631c5b593d738bf3e48692b1978f25e5'
MODEL = dict(sequence_len=512, vocab_size=8192, n_layer=2, n_head=2, n_kv_head=2, n_embd=128, window_pattern='L')


def read_rows(path): return [json.loads(l) for l in path.read_text().splitlines()]


def build_pack():
    path = ROOT/'data/curated-tracking-v1'
    pack = ct.build(); audit = json.loads(json.dumps(ct.audit(pack)))
    original = ct.original_rows(read_rows(ROOT/'data/carrier-orders-v1/train.jsonl'))
    if {r['trajectory'] for r in original} & {r['trajectory'] for s in pack.values() for r in s}:
        raise ValueError('Original source overlaps new trajectories')
    expected = dict(train=pack['train'], dev=pack['dev'], original=original)
    if path.exists():
        for split, rows in expected.items():
            if read_rows(path/(split+'.jsonl')) != rows: raise ValueError('Existing pack differs')
        meta=json.loads((path/'manifest.json').read_text())
        for n,h in meta['files_sha256'].items():
            if file_digest(path/n)!=h:raise ValueError('Pack hash changed')
        if meta['audit'] != audit:raise ValueError('Audit changed')
        return path
    path.mkdir(parents=True)
    for split, rows in expected.items():
        (path/(split+'.jsonl')).write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
    atomic_json(path/'manifest.json',dict(audit=audit, source_train_sha256=file_digest(ROOT/'data/carrier-orders-v1/train.jsonl'),
                generator_sha256=file_digest(ROOT/'curated_tracking.py'),
                files_sha256={p.name:file_digest(p) for p in path.glob('*.jsonl')}, final_test_read=False))
    return path


def load_tracker():
    import torch
    from entity_tracker import EntityTracker
    saved=torch.load(ROOT/'tracker.pt', map_location='cpu', weights_only=True)
    tracker=EntityTracker(**saved['model_config']); tracker.load_state_dict(saved['model_state_dict']);tracker.eval()
    for p in tracker.parameters():p.requires_grad_(False)
    return tracker


def hybrid_eval(model, rows, tokenizer, memory, label):
    from scripts.train_tracking_trace import predict
    items=ct.extraction_items(rows); unique={}
    for t in items:unique.setdefault(t['prompt'],t)
    selected=list(unique.values())
    encoded=[ct.encode(t['id'],t['prompt'],t['target'],tokenizer) for t in selected]
    raw=predict(model,encoded,tokenizer,20,memory,label)
    by_prompt={t['prompt']:raw[t['id']] for t in selected}
    extracted={t['id']:by_prompt[t['prompt']] for t in items}
    tracker=load_tracker();before={k:v.clone() for k,v in tracker.state_dict().items()}
    answers,histories,failures=ct.hybrid_rollout(tracker,rows,extracted)
    import torch
    if any(not torch.equal(before[k],v) for k,v in tracker.state_dict().items()):raise ValueError('Tracker changed')
    stats={}
    for category in ['overall']+sorted({r['category'] for r in rows}):
        group=rows if category=='overall' else [r for r in rows if r['category']==category]
        events=ct.extraction_items(group)
        stats[category]=dict(events=len(events),exact=sum(extracted[t['id']]==t['target'] for t in events),
            invalid_stories=sum(r['id'] in failures for r in group),
            all_states_correct=sum(len(histories[r['id']])==len(r['events']) and
                                  all(t['state']==s for t,s in zip(histories[r['id']],r['states'])) for r in group))
    # Oracle is diagnostic only, disjoint from primary extracted outputs.
    oracle={t['id']:t['target'] for t in items}
    ceiling,_,_=ct.hybrid_rollout(tracker,rows,oracle)
    return answers,dict(extracted=extracted,histories=histories,failures=failures,extraction=stats,oracle_scores=ct.score(rows,ceiling))


def worker(config):
    import torch
    import train
    from prepare import Tokenizer
    from mini_world_data import batch
    from training_continuation import StatefulBatches,capture
    from scripts.train_tracking_trace import predict
    from mini_world_memory import clear_phase_cache
    torch.set_num_threads(4);torch.manual_seed(config['seed'])
    rows={s:read_rows(ROOT/'data'/(s+'.jsonl')) for s in ('train','dev','original')}
    training=rows['original'] if config['arm']=='original' else rows['train']
    if config['smoke']:
        training=training[:16]
        rows['dev']=[r for c in ('familiar','wording','order','both','long') for r in [x for x in rows['dev'] if x['category']==c][:4]]
    tokenizer=Tokenizer.from_directory(str(ROOT/'tokenizer'))
    if file_digest(ROOT/'tokenizer/tokenizer.pkl')!=TOKEN_HASH:raise ValueError('Tokenizer mismatch')
    encoded=ct.examples(training,config['arm'],tokenizer)
    train.SOFTCAP=15.;train.LABEL_SMOOTHING=0.
    model=train.GPT(train.GPTConfig(**MODEL)).to('mps');model.init_weights();model.float()
    initial_tensor=model.transformer.wte.weight.detach().cpu().clone() if hasattr(model.transformer,'wte') else next(model.parameters()).detach().cpu().clone()
    optimizer=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=0.)
    batches=StatefulBatches(encoded,16,config['seed']);memory=[]
    def evaluate(group,label):
        if config['arm']=='hybrid':return hybrid_eval(model,group,tokenizer,memory,label)
        return predict(model,ct.examples(group,config['arm'],tokenizer),tokenizer,20,memory,label),{}
    initial,_=evaluate(rows['dev'][:4],'initial')
    memory.append(clear_phase_cache('before_training'))
    steps=0;tokens=0;losses=[];torch.mps.synchronize();start=time.monotonic()
    while steps<config['steps'] and time.monotonic()-start<config['seconds']:
        model.train();selected=next(batches);x,y=batch(selected,tokenizer.get_bos_token_id(),'mps')
        optimizer.zero_grad(set_to_none=True);loss=model(x,y)
        if not torch.isfinite(loss):raise ValueError('Nonfinite loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True);optimizer.step()
        torch.mps.synchronize();steps+=1;tokens+=int((y!=-1).sum().item());losses.append(loss.item())
        if steps%200==0:print(json.dumps(dict(step=steps,seconds=time.monotonic()-start,loss=losses[-1])),flush=True)
    elapsed=time.monotonic()-start
    optimizer.zero_grad(set_to_none=True)
    saved=capture(model,optimizer,batches,config_digest(config),steps,tokens,'mps');saved['model_config']=MODEL
    atomic_checkpoint(ROOT/'training_checkpoint.pt',saved)
    del saved,optimizer,batches,x,y,loss,selected
    memory.append(clear_phase_cache('after_training'))
    predictions,details=evaluate(rows['dev'],'development')
    training_predictions,train_details=evaluate(training,'training')
    reloaded=torch.load(ROOT/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    model.load_state_dict(reloaded['model_state_dict']);del reloaded
    reload_predictions,_=evaluate(rows['dev'][:4],'reload')
    if any(predictions[k]!=v for k,v in reload_predictions.items()):raise ValueError('Reload mismatch')
    final_tensor=model.transformer.wte.weight.detach().cpu() if hasattr(model.transformer,'wte') else next(model.parameters()).detach().cpu()
    changed=not torch.equal(initial_tensor,final_tensor)
    if not changed:raise ValueError('Weights did not change')
    scores=ct.score(rows['dev'],predictions)
    gates={c:s['accuracy']>=.95 and s['pair_accuracy']>=.9 for c,s in scores.items() if c!='overall'}
    result=dict(config=config,parameters=sum(p.numel() for p in model.parameters()),steps=steps,training_seconds=elapsed,
        supervised_tokens=tokens,training_examples=len(encoded),max_prompt_tokens=max(len(e['prompt']) for e in encoded),
        losses=losses,scores=scores,training_scores=ct.score(training,training_predictions),gates=gates,
        passed=all(gates.values()),weights_changed=changed,reload_matches=True,final_test_read=False)
    atomic_json(ROOT/'predictions.json',predictions);atomic_json(ROOT/'details.json',details)
    atomic_json(ROOT/'train_predictions.json',training_predictions);atomic_json(ROOT/'train_details.json',train_details)
    atomic_json(ROOT/'initial_predictions.json',initial)
    del model
    memory.append(clear_phase_cache('after_model_release'));result['memory']=memory
    atomic_json(ROOT/'result.json',result)
    print(json.dumps({k:result[k] for k in ('steps','training_seconds','scores','passed')}),flush=True)


def launch(arm,seed,smoke):
    from scripts.run_reconstructed import supervise
    data=build_pack();parent=ROOT/PARENT
    meta=json.loads((parent/'run.json').read_text())
    for n,h in {**meta['files_sha256'],**meta['outputs_sha256']}.items():
        if file_digest(parent/n)!=h:raise ValueError('Frozen parent changed: '+n)
    if file_digest(parent/'entity_tracker.py')!=file_digest(ROOT/'entity_tracker.py'):raise ValueError('Tracker source differs')
    run=ROOT/'runs'/('curated-tracking-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    sources=list(ROOT.glob('*.py'))+[ROOT/'experiment.json',ROOT/'pyproject.toml',ROOT/'uv.lock',ROOT/'docs/CURATED_TRACKING.md']
    for folder in ('scripts','lessons'):sources+=list((ROOT/folder).glob('*.py'))
    for p in sources:
        target=run/p.relative_to(ROOT);target.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(p,target)
    shutil.copytree(data,run/'data');(run/'tokenizer').mkdir()
    shutil.copy2(ROOT/TOKENIZER/'tokenizer.pkl',run/'tokenizer/tokenizer.pkl')
    shutil.copy2(parent/'training_checkpoint.pt',run/'tracker.pt')
    config=dict(arm=arm,seed=seed,smoke=smoke,steps=20 if smoke else 2000,seconds=30 if smoke else 180)
    atomic_json(run/'config.json',config)
    metadata=dict(status='running',parent=PARENT,parent_checkpoint_sha256=file_digest(parent/'training_checkpoint.pt'),
        config=config,files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
    atomic_json(run/'run.json',metadata);print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/run_curated_tracking.py'),'--worker'],run,run/'run.log',config['seconds']+600)
    metadata.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        metadata['outputs_sha256']={n:file_digest(run/n) for n in ('result.json','training_checkpoint.pt','predictions.json','details.json','train_predictions.json','train_details.json','initial_predictions.json')}
    if file_digest(parent/'training_checkpoint.pt')!=metadata['parent_checkpoint_sha256']:raise ValueError('Parent changed')
    atomic_json(run/'run.json',metadata)
    if code:raise SystemExit(code)


def main():
    p=argparse.ArgumentParser();p.add_argument('--arm',choices=['original','curated','hybrid'],default='original')
    p.add_argument('--seed',type=int,choices=[42,43],default=42);p.add_argument('--smoke',action='store_true')
    p.add_argument('--check',action='store_true');p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:worker(json.loads((ROOT/'config.json').read_text()))
    elif a.check:
        path=build_pack()
        from prepare import Tokenizer
        t=Tokenizer.from_directory(str(ROOT/TOKENIZER))
        for arm in ('original','curated','hybrid'):
            rows=read_rows(path/('original.jsonl' if arm=='original' else 'train.jsonl'))
            e=ct.examples(rows,arm,t);print(arm,len(e),max(len(x['prompt']) for x in e),flush=True)
        print((path/'manifest.json').read_text())
    else:launch(a.arm,a.seed,a.smoke)

if __name__=='__main__':main()
