"""Frozen common evaluation for the story-data scale experiment."""
import hashlib
import json
from pathlib import Path
import torch
from document_data import load_pools,weighted_records,packed_batches
from scripts.run_language_comparison import PROMPTS as OLD_PROMPTS,score_tasks
PROMPTS=OLD_PROMPTS+[
    'A rabbit promised to return a borrowed umbrella before sunset.',
    'Two friends built a small boat, but it sank when they put it in the pond.',
    'Nina found a seed in her pocket and decided to plant it beside the door.',
    'A young bear heard a strange noise outside its cave and went to investigate.',
]


def generate(model,tokenizer,prompts,limit,newline=False,sample=lambda _:None):
    results=[]
    with torch.inference_mode():
        for start in range(0,len(prompts),8):
            seq=[tokenizer.encode(p,prepend=tokenizer.get_bos_token_id()) for p in prompts[start:start+8]]
            outputs=[[] for _ in seq];done=[False]*len(seq)
            for _ in range(limit):
                lengths=[len(s) for s in seq]
                x=torch.full((len(seq),max(lengths)),tokenizer.get_bos_token_id(),dtype=torch.long,device='mps')
                for i,s in enumerate(seq):x[i,:len(s)]=torch.tensor(s,device='mps')
                logits=model(x)
                tokens=logits[torch.arange(len(seq),device='mps'),torch.tensor(lengths,device='mps')-1].argmax(-1).tolist()
                del logits,x
                for i,t in enumerate(tokens):
                    if done[i]:continue
                    if t in (tokenizer.get_bos_token_id(),1):done[i]=True;continue
                    outputs[i].append(t);seq[i].append(t)
                    if newline and '\n' in tokenizer.decode(outputs[i]):done[i]=True
                if all(done):break
            results.extend(tokenizer.decode(x) for x in outputs)
            torch.mps.empty_cache();sample('generation')
    return results


def evaluate(model,tokenizer,base,primary_ids,smoke=False,sample=lambda _:None):
    model.eval();losses={};stream_hashes={}
    specs=[('new_stories','data/story-scale-v1','stories',65536),('pilot_stories','data/small-language-curriculum-v1','stories',16384),('arithmetic','data/small-language-curriculum-v1','arithmetic',2048),('tracking','data/small-language-curriculum-v1','tracking',2048)]
    with torch.inference_mode():
        for name,relative,group,tokens in specs:
            pools,_=load_pools(base/relative,'validation')
            loader=packed_batches(weighted_records({group:pools[group]},{group:1},0),4,512)
            values=[];h=hashlib.sha256()
            for _ in range(1 if smoke else tokens//2048):
                x,y=next(loader);h.update(x.tobytes());h.update(y.tobytes())
                values.append(model(torch.tensor(x,device='mps'),torch.tensor(y,device='mps')).item())
            losses[name]=sum(values)/len(values);stream_hashes[name]=h.hexdigest()
            torch.mps.empty_cache();sample('loss_'+name)
    if smoke:
        predictions=[];scores={};prompts=PROMPTS[:1]
    else:
        rows=[r for r in map(json.loads,(base/'data/small-language-curriculum-v1/validation.jsonl').open()) if r['group']!='stories']
        raw=generate(model,tokenizer,[r['text'].rsplit('Answer:',1)[0]+'Answer:' for r in rows],16,True,sample)
        scores,predictions=score_tasks(rows,raw,primary_ids);prompts=PROMPTS
    stories=[dict(prompt=p,completion=c) for p,c in zip(prompts,generate(model,tokenizer,prompts,8 if smoke else 96,False,sample),strict=True)]
    return dict(losses=losses,stream_hashes=stream_hashes,scores=scores,predictions=predictions,stories=stories)
