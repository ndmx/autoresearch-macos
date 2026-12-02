"""Audit fixed story-scale checkpoints and independently replay saved evaluations."""
import argparse
from collections import defaultdict
import gc
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    ap=argparse.ArgumentParser();ap.add_argument('run');ap.add_argument('--replay',action='store_true');args=ap.parse_args()
    run=Path(args.run).resolve();meta=json.loads((run/'run.json').read_text())
    assert meta['status']=='completed' and not meta['smoke'];verified=0
    for values,base in ((meta['inputs_sha256'],Path('/')),(meta['source_sha256'],run),(meta['outputs_sha256'],run)):
        for name,h in values.items():assert file_digest(base/name)==h,name;verified+=1
    import torch
    import train
    from prepare import Tokenizer
    from document_data import load_pools,weighted_records,packed_batches
    from scripts.run_language_comparison import digest_state
    tokenizer=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'));torch.set_num_threads(4)
    qa=[r for r in map(json.loads,(ROOT/'data/small-language-curriculum-v1/validation.jsonl').open()) if r['group']!='stories']
    primary=set(json.loads((ROOT/'docs/records/small-language-arithmetic-evaluation.json').read_text())['primary_arithmetic_task_ids'])
    results={};replayed=[];blind=[];key={};common_hashes=None
    for name in meta['runs']:
        out=run/name;summary=json.loads((out/'result.json').read_text())
        assert summary['steps']==1024 and summary['tokens']==8388608 and summary['parameters']==19661000
        logs=[json.loads(l) for l in (out/'metrics.jsonl').open()]
        assert [r['step'] for r in logs]==list(range(1,1025))
        pools,_=load_pools(ROOT/meta['corpora'][summary['arm']],'train')
        stream=packed_batches(weighted_records({'stories':pools['stories']},{'stories':1},summary['seed']),4,2048)
        h=hashlib.sha256();checkpoints={}
        for step in range(1,1025):
            x,y=next(stream);h.update(x.tobytes());h.update(y.tobytes())
            if step not in (256,1024):continue
            e=json.loads((out/f'evaluation-{step}.json').read_text())
            assert e['input_stream_sha256']==h.hexdigest() and e['tokens']==step*8192
            assert e['initial_hash']==summary['initial_hash']
            assert file_digest(out/f'checkpoint-{step}.pt')==e['checkpoint_sha256']
            assert len(e['predictions'])==338 and len(e['stories'])==8
            if common_hashes is None:common_hashes=e['stream_hashes']
            assert common_hashes==e['stream_hashes']
            counts=defaultdict(list);pairs=defaultdict(list)
            for gold,p in zip(qa,e['predictions'],strict=True):
                assert gold['id']==p['id'] and gold['answer']==p['expected']
                correct=p['raw'].split('\n')[0].strip()==str(gold['answer']);assert correct==p['correct']
                category=('arithmetic_primary' if gold['id'] in primary else 'arithmetic_exposed') if gold['group']=='arithmetic' else 'tracking_'+gold['category']
                counts[category].append(correct)
                if gold['group']=='tracking':counts['tracking_all'].append(correct);pairs[gold['problem_group']].append(correct)
            scores={k:dict(correct=sum(v),total=len(v),accuracy=sum(v)/len(v)) for k,v in counts.items()}
            assert all(len(v)==2 for v in pairs.values())
            scores['tracking_pairs']=dict(correct=sum(all(v) for v in pairs.values()),total=len(pairs));assert scores==e['scores']
            checkpoint=torch.load(out/f'checkpoint-{step}.pt',map_location='cpu',weights_only=False)
            assert checkpoint['steps']==step and checkpoint['tokens']==step*8192
            assert checkpoint['input_stream_sha256']==h.hexdigest()
            adam_steps=[int(v['step']) for v in checkpoint['optimizer_state_dict']['state'].values() if 'step' in v]
            assert adam_steps and set(adam_steps)=={step}
            if args.replay:
                config=train.GPTConfig(**checkpoint['model_config'])
                with torch.device('meta'):model=train.GPT(config)
                model.to_empty(device='mps');model.init_weights();model.load_state_dict(checkpoint['model_state_dict']);model.eval()
                assert digest_state(model)==e['final_hash']!=summary['initial_hash']
                del checkpoint;gc.collect();torch.mps.empty_cache()
                with torch.inference_mode():
                    for label,relative,group,n in [('new_stories','data/story-scale-v1','stories',65536),('pilot_stories','data/small-language-curriculum-v1','stories',16384),('arithmetic','data/small-language-curriculum-v1','arithmetic',2048),('tracking','data/small-language-curriculum-v1','tracking',2048)]:
                        vp,_=load_pools(ROOT/relative,'validation');batches=packed_batches(weighted_records({group:vp[group]},{group:1},0),4,512);losses=[];vh=hashlib.sha256()
                        for _ in range(n//2048):
                            vx,vy=next(batches);vh.update(vx.tobytes());vh.update(vy.tobytes())
                            losses.append(model(torch.tensor(vx,device='mps'),torch.tensor(vy,device='mps')).item())
                        assert vh.hexdigest()==e['stream_hashes'][label]
                        assert abs(sum(losses)/len(losses)-e['losses'][label])<1e-5
                def decode(prompts,cap,newline):
                    all_outputs=[]
                    with torch.inference_mode():
                        for offset in range(0,len(prompts),8):
                            seq=[tokenizer.encode(p,prepend=tokenizer.get_bos_token_id()) for p in prompts[offset:offset+8]]
                            outputs=[[] for _ in seq];active=set(range(len(seq)))
                            for _ in range(cap):
                                lengths=[len(s) for s in seq]
                                x=torch.full((len(seq),max(lengths)),tokenizer.get_bos_token_id(),dtype=torch.long,device='mps')
                                for i,s in enumerate(seq):x[i,:len(s)]=torch.tensor(s,device='mps')
                                z=model(x);tokens=[int(z[i,n-1].argmax().item()) for i,n in enumerate(lengths)];del x,z
                                for i in list(active):
                                    t=tokens[i]
                                    if t in (tokenizer.get_bos_token_id(),1):active.remove(i);continue
                                    outputs[i].append(t);seq[i].append(t)
                                    if newline and '\n' in tokenizer.decode(outputs[i]):active.remove(i)
                                if not active:break
                            all_outputs.extend(tokenizer.decode(s) for s in outputs);torch.mps.empty_cache()
                    return all_outputs
                assert decode([r['text'].rsplit('Answer:',1)[0]+'Answer:' for r in qa],16,True)==[p['raw'] for p in e['predictions']]
                assert decode([s['prompt'] for s in e['stories']],96,False)==[s['completion'] for s in e['stories']]
                del model;gc.collect();torch.mps.empty_cache();replayed.append(name+':'+str(step));print('Replayed',name,step,flush=True)
            else:del checkpoint
            if step==1024:
                for i,s in enumerate(e['stories']):
                    label=hashlib.sha256(('story-scale-review-v1:'+name+':'+str(i)).encode()).hexdigest()[:12]
                    blind.append(dict(label=label,**s));key[label]=dict(run=name,prompt_index=i)
            checkpoints[str(step)]={k:v for k,v in e.items() if k not in ('predictions','stories')}
        results[name]=dict(checkpoints=checkpoints,training_seconds=summary['training_seconds'],initial_hash=summary['initial_hash'],memory=dict(max_sampled_tensors=max(m['tensors'] for m in summary['memory']),max_sampled_driver=max(m['driver'] for m in summary['memory']),after_release=summary['memory'][-1]))
    comparisons={}
    for seed in (42,43):
        a=results[f'small-{seed}'];b=results[f'large-{seed}'];assert a['initial_hash']==b['initial_hash']
        comparisons[str(seed)]={step:dict(relative_new_story_nll_reduction=1-b['checkpoints'][step]['losses']['new_stories']/a['checkpoints'][step]['losses']['new_stories']) for step in ('256','1024')}
    record=dict(run=run.name,hashes_verified=verified,replayed=replayed,results=results,comparisons=comparisons,verification_script_sha256=file_digest(Path(__file__)),story_review='See separate story-scale-story-review.json and story-scale-decision.json; loss gate alone not full success.')
    atomic_json(ROOT/'docs/records/story-scale-result.json',record)
    atomic_json(ROOT/'docs/records/story-scale-blind-stories.json',sorted(blind,key=lambda s:s['label']))
    atomic_json(ROOT/'docs/records/story-scale-story-key.json',key)
    print(json.dumps(comparisons,indent=2))

if __name__=='__main__':main()
