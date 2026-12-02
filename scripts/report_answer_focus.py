"""Audit paired fine-tuning objectives and replay saved checkpoints."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json


def main():
    ap=argparse.ArgumentParser();ap.add_argument('run');ap.add_argument('--replay',action='store_true');args=ap.parse_args()
    run=Path(args.run).resolve();m=json.loads((run/'run.json').read_text())
    assert m['status']=='completed' and not m['smoke']
    checked=0
    for collection,base in ((m['source_sha256'],run),(m['outputs_sha256'],run),(m['inputs_sha256'],Path('/'))):
        for path,h in collection.items():assert file_digest(base/path)==h,path;checked+=1
    rows=[json.loads(l) for l in (ROOT/'data/small-language-curriculum-v1/validation.jsonl').read_text().splitlines()]
    qa=[r for r in rows if r['group']!='stories']
    primary=set(json.loads((ROOT/'docs/records/small-language-arithmetic-evaluation.json').read_text())['primary_arithmetic_task_ids'])
    results={};blind=[];mapping={};replayed=[]
    for name in m['runs']:
        path=run/name;r=json.loads((path/'result.json').read_text())
        assert r['steps']==128 and r['tokens']==1048576 and r['parameters']==19661000
        predictions=json.loads((path/'predictions.json').read_text());assert len(predictions)==338
        scores=defaultdict(list);pairs=defaultdict(list)
        for gold,p in zip(qa,predictions,strict=True):
            assert gold['id']==p['id'] and gold['answer']==p['expected']
            correct=p['raw'].split('\n')[0].strip()==str(gold['answer']);assert correct==p['correct']
            group=('arithmetic_primary' if gold['id'] in primary else 'arithmetic_exposed') if gold['group']=='arithmetic' else 'tracking_'+gold['category']
            scores[group].append(correct)
            if gold['group']=='tracking':scores['tracking_all'].append(correct);pairs[gold['problem_group']].append(correct)
        computed={k:dict(correct=sum(v),total=len(v),accuracy=sum(v)/len(v)) for k,v in scores.items()}
        assert all(len(v)==2 for v in pairs.values())
        computed['tracking_pairs']=dict(correct=sum(all(v) for v in pairs.values()),total=len(pairs))
        assert computed==r['scores']
        logs=[json.loads(l) for l in (path/'metrics.jsonl').read_text().splitlines()]
        assert [l['step'] for l in logs]==list(range(1,129))
        r['candidate_nll']=sum(r['losses']['curated/'+g]*w for g,w in dict(stories=.6,arithmetic=.2,tracking=.2).items())
        r['old_nll']=sum(r['losses']['old/'+g]*w for g,w in dict(code=.3,math=.3,conversation=.25,bible=.15).items())
        r['memory_summary']=dict(max_sampled_tensors=max(x['tensors'] for x in r['memory']),max_sampled_driver=max(x['driver'] for x in r['memory']),after_release=r['memory'][-1])
        results[name]=r
        stories=json.loads((path/'stories.json').read_text())
        for i,s in enumerate(stories):
            label=hashlib.sha256(('answer-focus-story-v1:'+name+':'+str(i)).encode()).hexdigest()[:10]
            blind.append(dict(label=label,**s));mapping[label]=dict(run=name,prompt_index=i)
        if args.replay:
            import torch
            import train
            from prepare import Tokenizer
            from document_data import load_pools,weighted_records,packed_batches
            from scripts.run_answer_focus import digest_state
            torch.set_num_threads(4)
            checkpoint=torch.load(path/'training_checkpoint.pt',map_location='cpu',weights_only=False)
            assert checkpoint['steps']==128 and checkpoint['tokens']==1048576
            assert checkpoint['total_steps']==384 and checkpoint['total_tokens']==3145728
            assert checkpoint['counts']==r['counts']
            assert checkpoint['input_stream_sha256']==r['input_stream_sha256']
            assert checkpoint['mask_stream_sha256']==r['mask_stream_sha256']
            adam_steps=[int(v['step']) for v in checkpoint['optimizer_state_dict']['state'].values() if 'step' in v]
            assert adam_steps and set(adam_steps)=={128}
            config=train.GPTConfig(**checkpoint['model_config'])
            with torch.device('meta'):model=train.GPT(config)
            model.to_empty(device='mps');model.init_weights();model.load_state_dict(checkpoint['model_state_dict']);model.eval()
            assert digest_state(model)==r['final_hash']!=r['initial_hash']
            del checkpoint
            tokenizer=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'))
            def decode(prompts,limit,newline):
                all_outputs=[]
                with torch.inference_mode():
                    for offset in range(0,len(prompts),8):
                        seq=[tokenizer.encode(p,prepend=tokenizer.get_bos_token_id()) for p in prompts[offset:offset+8]]
                        outputs=[[] for _ in seq];active=set(range(len(seq)))
                        for t in range(limit):
                            lengths=[len(x) for x in seq]
                            x=torch.full((len(seq),max(lengths)),tokenizer.get_bos_token_id(),device='mps',dtype=torch.long)
                            for i,s in enumerate(seq):x[i,:len(s)]=torch.tensor(s,device='mps')
                            z=model(x);tokens=[int(z[i,n-1].argmax().item()) for i,n in enumerate(lengths)];del x,z
                            for i in list(active):
                                token=tokens[i]
                                if token in (tokenizer.get_bos_token_id(),1):active.remove(i);continue
                                outputs[i].append(token);seq[i].append(token)
                                if newline and '\n' in tokenizer.decode(outputs[i]):active.remove(i)
                            if not active:break
                        all_outputs.extend(tokenizer.decode(x) for x in outputs);torch.mps.empty_cache()
                return all_outputs
            raw=decode([r['text'].rsplit('Answer:',1)[0]+'Answer:' for r in qa],16,True)
            assert raw==[p['raw'] for p in predictions]
            assert decode([s['prompt'] for s in stories],64,False)==[s['completion'] for s in stories]
            with torch.inference_mode():
                for arm,relative in m['corpora'].items():
                    pools,_=load_pools(ROOT/relative,'validation')
                    for g,pool in pools.items():
                        stream=packed_batches(weighted_records({g:pool},{g:1},0),1,512);losses=[]
                        for _ in range(4):
                            x,y=next(stream);losses.append(model(torch.tensor(x,device='mps'),torch.tensor(y,device='mps')).item())
                        assert abs(sum(losses)/4-r['losses'][arm+'/'+g])<1e-5
            del model;torch.mps.empty_cache();replayed.append(name);print('Replayed',name,flush=True)
    # Rebuild all paired inputs and supervision metadata, without training.
    import numpy as np
    from answer_focus import metadata_pools,decode_batch
    from prepare import Tokenizer
    from document_data import load_pools,weighted_records,packed_batches
    tokenizer=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'))
    annotated,weights=metadata_pools(ROOT/m['corpora']['curated'],tokenizer)
    original,_=load_pools(ROOT/m['corpora']['curated'],'train')
    paired={}
    for seed in (42,43):
        full=results[f'full-{seed}'];focus=results[f'focus-{seed}']
        parent_path=Path(m['parents'][str(seed)]['checkpoint']).parent
        parent_meta=json.loads((parent_path.parent/'run.json').read_text())
        assert file_digest(parent_path/'result.json')==parent_meta['outputs_sha256'][str((parent_path/'result.json').relative_to(parent_path.parent))]
        parent=json.loads((parent_path/'result.json').read_text())
        assert full['initial_hash']==focus['initial_hash']==parent['final_hash']
        ih=hashlib.sha256();mh=hashlib.sha256();targets=[0,0,0];eligible=[0,0,0]
        stream=packed_batches(weighted_records(annotated,weights,seed+1000),4,2048)
        unchanged=packed_batches(weighted_records(original,weights,seed+1000),4,2048)
        for _ in range(128):
            x,y,g,mask=decode_batch(*next(stream),tokenizer.get_bos_token_id());ox,oy=next(unchanged)
            assert np.array_equal(x,ox) and np.array_equal(y,oy)
            ih.update(x.tobytes());ih.update(y.tobytes());mh.update(g.tobytes());mh.update(mask.tobytes())
            for k in range(3):targets[k]+=int((g==k).sum());eligible[k]+=int(((g==k)&mask).sum())
        assert full['input_stream_sha256']==focus['input_stream_sha256']==ih.hexdigest()
        assert full['mask_stream_sha256']==focus['mask_stream_sha256']==mh.hexdigest()
        assert full['counts']==dict(targets=targets,eligible=eligible,supervised=targets)
        assert focus['counts']==dict(targets=targets,eligible=eligible,supervised=eligible)
        arithmetic=focus['scores']['arithmetic_primary']['correct']
        arithmetic_gate=arithmetic>=full['scores']['arithmetic_primary']['correct']+2 and arithmetic>=parent['scores']['arithmetic_primary']['correct']+2
        tracking_gate=all(focus['scores'][g]['correct']>=max(full['scores'][g]['correct'],parent['scores'][g]['correct']) for g in ('tracking_all','tracking_pairs'))
        story_change_parent=focus['losses']['curated/stories']/parent['losses']['curated/stories']-1
        story_change_full=focus['losses']['curated/stories']/full['losses']['curated/stories']-1
        story_gate=story_change_parent<=.05 and story_change_full<=.05
        paired[str(seed)]=dict(parent_scores=parent['scores'],parent_story_nll=parent['losses']['curated/stories'],arithmetic_gate=arithmetic_gate,tracking_gate=tracking_gate,story_gate=story_gate,story_nll_change_vs_parent=story_change_parent,story_nll_change_vs_full=story_change_full,prefer_focus=arithmetic_gate and tracking_gate and story_gate,reliable=all(focus['scores'][g]['accuracy']>=.95 for g in ('arithmetic_primary','tracking_all')))
    brief={n:{k:v for k,v in r.items() if k not in ('memory',)} for n,r in results.items()}
    output=ROOT/'docs/records/answer-focus-result.json'
    atomic_json(output,dict(run=run.name,hashes_verified=checked,verification_script_sha256=file_digest(Path(__file__)),replayed=replayed,results=brief,paired=paired,story_review='Ratings and final gates belong to the separate answer-focus-story-review.json and answer-focus-decision.json records; this verifier does not assign subjective ratings.'))
    atomic_json(ROOT/'docs/records/answer-focus-blind-stories.json',sorted(blind,key=lambda s:s['label']))
    atomic_json(ROOT/'docs/records/answer-focus-story-key.json',mapping)
    print(json.dumps(dict(run=run.name,paired=paired),indent=2))

if __name__=='__main__':main()
