"""Verify paired precision training, replay first updates and final predictions."""
import argparse
import gc
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    ap=argparse.ArgumentParser();ap.add_argument('run');ap.add_argument('--audit-only',choices=['bf16-42','fp32-42','bf16-43','fp32-43']);a=ap.parse_args();run=Path(a.run).resolve();meta=json.loads((run/'run.json').read_text());assert meta['status']=='completed' and not meta['smoke']
    checked=0
    for mapping,base in ((meta['inputs_sha256'],Path('/')),(meta['source_sha256'],run),(meta['outputs_sha256'],run)):
        for n,h in mapping.items():assert file_digest(base/n)==h,n;checked+=1
    import torch
    import train
    from prepare import Tokenizer
    from document_data import load_pools,weighted_records,packed_batches
    from embedding_precision import configure,embeddings,restore,before_audit,after_audit
    from scripts.run_language_comparison import digest_state
    from story_continuation import tree_digest
    torch.set_num_threads(4);train.device_type='mps';tok=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'))
    results={};blind=[];key={};streams=None
    for name in meta['runs']:
        if a.audit_only and name!=a.audit_only:continue
        out=run/name;r=json.loads((out/'result.json').read_text());arm=r['precision'];seed=r['seed'];assert r['steps']==2176 and r['tokens']==17825792
        logs=[json.loads(l) for l in (out/'metrics.jsonl').open()];assert [l['step'] for l in logs]==list(range(1,129))
        pool,_=load_pools(ROOT/'data/story-scale-v1','train');stream=packed_batches(weighted_records({'stories':pool['stories']},{'stories':1},seed),4,2048);h=hashlib.sha256();first=None
        for i in range(2176):
            x,y=next(stream);h.update(x.tobytes());h.update(y.tobytes())
            if i==2048:first=(x.copy(),y.copy())
        assert h.hexdigest()==r['input_stream_sha256']
        parent=torch.load(meta['parents'][str(seed)]['checkpoint'],map_location='cpu',weights_only=False)
        assert tree_digest({k:v.float() for k,v in parent['model_state_dict'].items()})==r['numerical_start']
        def model_from(c,precision):
            with torch.device('meta'):m=train.GPT(train.GPTConfig(**c['model_config']))
            m.to_empty(device='mps');m.init_weights();configure(m,precision);m.load_state_dict(c['model_state_dict']);return m
        model=model_from(parent,'bf16');configure(model,arm);assert digest_state(model)==r['initial_hash']
        cfg=json.loads((ROOT/'experiment.json').read_text())['train'];opt=model.setup_optimizer(unembedding_lr=cfg['UNEMBEDDING_LR'],embedding_lr=cfg['EMBEDDING_LR'],matrix_lr=cfg['MATRIX_LR'],weight_decay=cfg['WEIGHT_DECAY'],adam_betas=tuple(cfg['ADAM_BETAS']),scalar_lr=cfg['SCALAR_LR'],muon_beta2=cfg['MUON_BETA2'],muon_ns_steps=cfg['MUON_NS_STEPS']);restore(opt,parent['optimizer_state_dict'])
        for group in opt.param_groups:
            group['lr']=group['initial_lr']*.05
            if group['kind']=='muon':group.update(momentum=.95,weight_decay=0.)
        def losses(m,expected):
            m.eval()
            with torch.inference_mode():
                for label,corpus,n in [('new_stories','story-scale-v1',65536),('pilot_stories','small-language-curriculum-v1',16384)]:
                    pools,_=load_pools(ROOT/'data'/corpus,'validation');loader=packed_batches(weighted_records({'stories':pools['stories']},{'stories':1},0),4,512);values=[];sha=hashlib.sha256()
                    for _ in range(n//2048):
                        x,y=next(loader);sha.update(x.tobytes());sha.update(y.tobytes());values.append(m(torch.tensor(x,device='mps'),torch.tensor(y,device='mps')).item())
                    assert abs(sum(values)/len(values)-expected['losses'][label])<1e-5
                    assert sha.hexdigest()==expected['stream_hashes'][label]
        initial=json.loads((out/'initial-evaluation.json').read_text());losses(model,initial)
        torch.set_rng_state(parent['cpu_rng']);torch.mps.set_rng_state(parent['mps_rng']);del parent;gc.collect();torch.mps.empty_cache();model.train()
        loss=model(torch.tensor(first[0],device='mps'),torch.tensor(first[1],device='mps'));assert abs(loss.item()-logs[0]['loss'])<1e-5;loss.backward();audit=before_audit(model,opt);opt.step();actual=after_audit(model,audit)
        assert actual==json.loads((out/'rounding.json').read_text()), (name, actual, json.loads((out/'rounding.json').read_text()));model.zero_grad(set_to_none=True);first_update_replay_hash=digest_state(model);first_update_hash_match=first_update_replay_hash==r['first_update_hash']
        if a.audit_only:
            print(json.dumps(dict(arm=name,audit_matches=True,first_update_hash_match=first_update_hash_match,replay_hash=first_update_replay_hash,saved_hash=r['first_update_hash'])));return
        del loss,audit,opt,model,group;gc.collect();torch.mps.empty_cache()
        c=torch.load(out/'checkpoint.pt',map_location='cpu',weights_only=False);assert c['steps']==2176 and c['input_stream_sha256']==h.hexdigest()
        assert {s['step'] for s in c['optimizer_state_dict']['state'].values() if 'step' in s}=={2176}
        bf16_state_elements=sum(v.numel() for s in c['optimizer_state_dict']['state'].values() for v in s.values() if isinstance(v,torch.Tensor) and v.dtype==torch.bfloat16)
        assert bf16_state_elements==(18874368 if arm=='bf16' else 0)
        model=model_from(c,arm);assert digest_state(model)==c['final_hash']==r['final_hash']!=r['initial_hash']
        for p in embeddings(model).values():assert p.dtype==(torch.float32 if arm=='fp32' else torch.bfloat16)
        del c,p;gc.collect();torch.mps.empty_cache();e=json.loads((out/'evaluation.json').read_text());assert len(e['stories'])==16;losses(model,e)
        if streams is None:streams=e['stream_hashes']
        assert e['stream_hashes']==initial['stream_hashes']==streams
        predictions=[]
        with torch.inference_mode():
            for start in (0,8):
                prompts=[s['prompt'] for s in e['stories'][start:start+8]];seq=[tok.encode(p,prepend=tok.get_bos_token_id()) for p in prompts];output=[[] for _ in seq];active=set(range(8))
                for _ in range(96):
                    lengths=[len(s) for s in seq];x=torch.full((8,max(lengths)),tok.get_bos_token_id(),dtype=torch.long,device='mps')
                    for i,s in enumerate(seq):x[i,:len(s)]=torch.tensor(s,device='mps')
                    z=model(x);tokens=[int(z[i,n-1].argmax().item()) for i,n in enumerate(lengths)];del x,z
                    for i in list(active):
                        t=tokens[i]
                        if t in (tok.get_bos_token_id(),1):active.remove(i);continue
                        output[i].append(t);seq[i].append(t)
                    if not active:break
                predictions += [tok.decode(s) for s in output]
        assert predictions==[s['completion'] for s in e['stories']]
        for i,s in enumerate(e['stories']):
            label=hashlib.sha256(f'precision-review-v1:{name}:{i}'.encode()).hexdigest()[:12];blind.append(dict(label=label,**s));key[label]=dict(run=name,prompt_index=i)
        sums={k:sum(v[k] for v in actual.values()) for k in ('elements','active_gradient','fp32_shadow_changed','actual_changed','unchanged_despite_fp32_change','erased_by_storage_cast_alone')}
        sums['unchanged_fraction_of_shadow_changes']=sums['unchanged_despite_fp32_change']/sums['fp32_shadow_changed']
        results[name]=dict(first_update_hash_match=first_update_hash_match,first_update_replay_hash=first_update_replay_hash,first_update_saved_hash=r['first_update_hash'],initial=initial['losses'],final=e['losses'],rounding=sums,rounding_by_tensor=actual,training_seconds=r['training_seconds'],numerical_start=r['numerical_start'],input_stream_sha256=r['input_stream_sha256'],memory=dict(max_sampled_driver=max(m['driver'] for m in r['memory']),max_sampled_tensors=max(m['tensors'] for m in r['memory']),restored=r['memory'][0],released=r['memory'][-1]))
        del model;gc.collect();torch.mps.empty_cache();print('Verified/replayed',name,flush=True)
    for seed in (42,43):
        b=results[f'bf16-{seed}'];f=results[f'fp32-{seed}'];assert b['numerical_start']==f['numerical_start'] and b['input_stream_sha256']==f['input_stream_sha256']
    record=dict(run=run.name,hashes_verified=checked,results=results,replayed_first_update_audits=4,exact_first_update_hash_matches=sum(r['first_update_hash_match'] for r in results.values()),replayed_final_stories=64,replayed_loss_values=16,script_sha256=file_digest(Path(__file__)))
    atomic_json(ROOT/'docs/records/embedding-precision-result.json',record);atomic_json(ROOT/'docs/records/embedding-precision-blind.json',sorted(blind,key=lambda r:r['label']));atomic_json(ROOT/'docs/records/embedding-precision-key.json',key)
    print('AUDITS/FINAL CHECKPOINTS VERIFIED; first-update hash matches',record['exact_first_update_hash_matches'],'/4',flush=True)

if __name__=='__main__':main()
