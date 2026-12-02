"""Verify provenance, rebuild streams, and replay saved checkpoint inference."""
import argparse
import gc
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    p=argparse.ArgumentParser();p.add_argument('run');a=p.parse_args();run=Path(a.run).resolve();meta=json.loads((run/'run.json').read_text());assert meta['status']=='completed' and not meta['smoke']
    checked=0
    for mapping,base in ((meta['inputs_sha256'],Path('/')),(meta['source_sha256'],run),(meta['outputs_sha256'],run)):
        for n,h in mapping.items():assert file_digest(base/n)==h,n;checked+=1
    import torch
    import train
    from prepare import Tokenizer
    from short_continuations import build,batches
    from short_continuation_eval import evaluate
    from scripts.run_language_comparison import digest_state
    torch.set_num_threads(4);train.device_type='mps';tok=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'));pack=build()
    # JSON normalizes tuples, so compare canonical serialized records.
    for split,rows in pack.items():assert ''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)==(ROOT/'data/short-continuations-v1'/f'{split}.jsonl').read_text()
    evaluations={};blind=[];key={};results={}
    def close(expected,actual,path=''):
        if isinstance(expected,dict):
            assert expected.keys()==actual.keys(),path
            for k in expected:close(expected[k],actual[k],path+'/'+k)
        elif isinstance(expected,list):
            assert len(expected)==len(actual),path
            for i,(e,v) in enumerate(zip(expected,actual)):close(e,v,path+'/'+str(i))
        elif isinstance(expected,float):assert abs(expected-actual)<1e-5,(path,expected,actual)
        else:assert expected==actual,(path,expected,actual)
    for name in ['parent-42','control-42','targeted-42','parent-43','control-43','targeted-43']:
        arm,seed=name.split('-');seed=int(seed)
        if arm=='parent':path=Path(meta['parents'][str(seed)]);ep=run/f'control-{seed}/parent-evaluation.json'
        else:
            path=run/name/'checkpoint.pt';ep=run/name/'evaluation.json';r=json.loads((run/name/'result.json').read_text());c=torch.load(path,map_location='cpu',weights_only=False)
            assert c['steps']==r['steps']==128 and c['input_tokens']==1048576 and c['total_steps']==2176
            assert {s['step'] for s in c['optimizer_state_dict']['state'].values() if 'step' in s}=={128}
            h=hashlib.sha256();shared=hashlib.sha256();counts=0;loader=batches(ROOT,pack['train'],tok,seed,arm)
            for _ in range(128):
                x,y,m=next(loader)
                for v in (x,y,m):h.update(v.tobytes())
                shared.update(x[:2].tobytes());shared.update(y[:2].tobytes());counts+=int(m.sum())
            assert h.hexdigest()==r['input_mask_sha256']==c['input_mask_sha256'];assert shared.hexdigest()==r['shared_broad_sha256']==c['shared_broad_sha256'];assert counts==r['supervised_tokens']==c['supervised_tokens'];results[name]=r
            del c,loader
        c=torch.load(path,map_location='cpu',weights_only=False)
        with torch.device('meta'):model=train.GPT(train.GPTConfig(**c['model_config']))
        model.to_empty(device='mps');model.init_weights();model.load_state_dict(c['model_state_dict']);assert digest_state(model)==c['final_hash'];assert model.transformer.wte.weight.dtype==torch.bfloat16;del c;gc.collect();torch.mps.empty_cache()
        saved=json.loads(ep.read_text());replayed=evaluate(model,tok,ROOT);close(saved,replayed);evaluations[name]=saved
        for domain,stories in [('broad',saved['broad']['stories']),('short',saved['short_stories'])]:
            for i,s in enumerate(stories):
                label=hashlib.sha256(f'checked-short-v1:{name}:{domain}:{i}'.encode()).hexdigest()[:12];blind.append(dict(label=label,domain=domain,prompt=s['prompt'],completion=s['completion']));key[label]=dict(model=name,domain=domain,index=i)
        del model,replayed;gc.collect();torch.mps.empty_cache();print('REPLAYED',name,flush=True)
    for seed in (42,43):
        c=results[f'control-{seed}'];t=results[f'targeted-{seed}'];assert c['initial_hash']==t['initial_hash'] and c['shared_broad_sha256']==t['shared_broad_sha256']
    record=dict(run=run.name,hashes_verified=checked,evaluations=evaluations,training=results,replayed_models=6,replayed_stories=144,script_sha256=file_digest(Path(__file__)))
    atomic_json(ROOT/'docs/records/short-continuations-result.json',record);atomic_json(ROOT/'docs/records/short-continuations-blind.json',sorted(blind,key=lambda x:x['label']));atomic_json(ROOT/'docs/records/short-continuations-key.json',key)

if __name__=='__main__':main()
