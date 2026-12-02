"""Rebuild input streams and independently replay all size-comparison checkpoints."""
import argparse
import gc
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json


def main():
    p=argparse.ArgumentParser();p.add_argument('run');a=p.parse_args();run=Path(a.run).resolve();meta=json.loads((run/'run.json').read_text());assert meta['status']=='completed' and not meta['smoke'];checks=0
    for mapping,base in ((meta['inputs_sha256'],Path('/')),(meta['source_sha256'],run),(meta['outputs_sha256'],run)):
        for n,h in mapping.items():assert file_digest(base/n)==h,n;checks+=1
    # Replay imports the working tree: establish its equivalence to frozen code.
    live_sources=0
    for n,h in meta['source_sha256'].items():
        relative=Path(n).relative_to('source')
        if relative.suffix=='.py':
            assert file_digest(ROOT/relative)==h,relative
            live_sources+=1
    import torch
    import train
    from prepare import Tokenizer
    from prose_eval import evaluate
    from document_data import load_pools,weighted_records,packed_batches
    from scripts.run_language_comparison import digest_state
    torch.set_num_threads(4);train.device_type='mps';tok=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'));spec=meta['config'];results={};blind=[];key={};stream_hashes={}
    def audit_stopping(model,stories):
        # Token1 is a control byte in this tokenizer, not EOS. Independently
        # verify that the legacy extra stop condition never affects this batch.
        with torch.inference_mode():
            for start in range(0,len(stories),8):
                rows=stories[start:start+8];seq=[tok.encode(r['prompt'],prepend=tok.get_bos_token_id()) for r in rows];outputs=[[] for _ in rows];active=set(range(len(rows)))
                for _ in range(96):
                    lengths=[len(v) for v in seq];x=torch.full((len(rows),max(lengths)),tok.get_bos_token_id(),dtype=torch.long,device='mps')
                    for i,v in enumerate(seq):x[i,:len(v)]=torch.tensor(v,device='mps')
                    z=model(x);tokens=[int(z[i,n-1].argmax().item()) for i,n in enumerate(lengths)];del x,z
                    for i in list(active):
                        t=tokens[i];assert t!=1,'Legacy stop-token defect affects this output; report separately'
                        if t==tok.get_bos_token_id():active.remove(i);continue
                        outputs[i].append(t);seq[i].append(t)
                    if not active:break
                assert [tok.decode(v) for v in outputs]==[r['completion'] for r in rows]
    for name in meta['runs']:
        arm,seed=name.split('-');seed=int(seed);out=run/name;r=json.loads((out/'result.json').read_text());assert r['steps']==4096 and r['tokens']==33554432
        logs=[json.loads(l) for l in (out/'metrics.jsonl').open()];assert [l['step'] for l in logs]==list(range(1,4097))
        pools,_=load_pools(ROOT/'data/prose-scale-v1','train');loader=packed_batches(weighted_records(pools,{'stories':1},seed),16,512);h=hashlib.sha256();states={}
        for i in range(4096):
            x,y=next(loader);h.update(x.tobytes());h.update(y.tobytes())
            if i+1 in spec['milestones']:states[i+1]=h.hexdigest()
        assert h.hexdigest()==r['input_stream_sha256'];evaluations={}
        for step in spec['milestones']:
            c=torch.load(out/f'checkpoint-{step}.pt',map_location='cpu',weights_only=False);assert c['steps']==step and c['tokens']==step*8192 and c['input_stream_sha256']==states[step]
            assert {s['step'] for s in c['optimizer_state_dict']['state'].values() if 'step' in s}=={step}
            bf16_elements=sum(v.numel() for state in c['optimizer_state_dict']['state'].values() for v in state.values() if isinstance(v,torch.Tensor) and v.dtype==torch.bfloat16)
            assert bf16_elements==({'small':9437184,'large':18874368}[arm])
            for tensor_name,tensor in c['model_state_dict'].items():
                expected=torch.bfloat16 if tensor_name=='transformer.wte.weight' or tensor_name.startswith('value_embeds.') else torch.float32
                assert tensor.dtype==expected,(tensor_name,tensor.dtype)
            with torch.device('meta'):model=train.GPT(train.GPTConfig(**c['model_config']))
            model.to_empty(device='mps');model.init_weights();model.load_state_dict(c['model_state_dict']);assert digest_state(model)==c['final_hash']!=c['initial_hash'];assert sum(p.numel() for p in model.parameters())==r['parameters']==c['parameters'];assert model.transformer.wte.weight.dtype==torch.bfloat16;del c;gc.collect();torch.mps.empty_cache()
            e=json.loads((out/f'evaluation-{step}.json').read_text());replay=evaluate(model,tok,ROOT,spec,stories=step==4096)
            for k,v in replay['losses'].items():assert abs(v-e['losses'][k])<1e-5
            assert replay['stream_hashes']==e['stream_hashes'];assert replay['stories']==e['stories'];assert e['input_stream_sha256']==states[step]
            if stream_hashes:assert e['stream_hashes']==stream_hashes
            stream_hashes=e['stream_hashes'];evaluations[str(step)]=e
            if step==4096:
                assert len(e['stories'])==24;audit_stopping(model,e['stories'])
                for i,s in enumerate(e['stories']):
                    label=hashlib.sha256(f'prose-scale-v1:{name}:{i}'.encode()).hexdigest()[:12];blind.append(dict(label=label,**s));key[label]=dict(model=name,index=i)
            del model,replay;gc.collect();torch.mps.empty_cache();print('REPLAYED',name,step,flush=True)
        results[name]=dict(parameters=r['parameters'],training_seconds=r['training_seconds'],input_stream_sha256=r['input_stream_sha256'],evaluations=evaluations,memory=dict(max_driver=max(m['driver'] for m in r['memory']),max_tensors=max(m['tensors'] for m in r['memory']),released=r['memory'][-1]))
    for seed in spec['seeds']:assert results[f'small-{seed}']['input_stream_sha256']==results[f'large-{seed}']['input_stream_sha256']
    atomic_json(ROOT/'docs/records/prose-scale-result.json',dict(run=run.name,hashes_verified=checks,live_python_sources_verified=live_sources,replayed_checkpoints=8,replayed_loss_values=16,replayed_stories=96,independent_bos_only_generations=96,legacy_stop_id_1_used=False,results=results,script_sha256=file_digest(Path(__file__))))
    atomic_json(ROOT/'docs/records/prose-scale-blind.json',sorted(blind,key=lambda x:x['label']));atomic_json(ROOT/'docs/records/prose-scale-key.json',key)

if __name__=='__main__':main()
