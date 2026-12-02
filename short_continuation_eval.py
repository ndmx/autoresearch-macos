"""Teacher-forced preferences are reported separately from free generations."""
from collections import defaultdict
import json
import torch
from short_continuations import encode,KINDS
from precision_eval import evaluate as broad_evaluate
from story_scale_eval import generate


def selected_rows(base,smoke=False):
    data={s:[json.loads(l) for l in (base/'data/short-continuations-v1'/f'{s}.jsonl').open()] for s in ('train','combinations','arrangements')}
    data['train']=[r for k in KINDS for r in [v for v in data['train'] if v['kind']==k][:8]]
    if smoke:data={k:v[:2] for k,v in data.items()}
    return data


def evaluate(model,tok,base,smoke=False):
    model.eval();extra=json.loads((base/'experiments/story-decoding-v1.json').read_text())['prompts']
    broad=broad_evaluate(model,tok,base,extra,stories=not smoke,smoke=smoke)
    data=selected_rows(base,smoke);details={};summaries={}
    for split,rows in data.items():
        variants=[dict(r,completion=text) for r in rows for text in [r['completion'],*r['negatives'].values()]];scores=[]
        with torch.inference_mode():
            for start in range(0,len(variants),8):
                encoded=[encode(r,tok) for r in variants[start:start+8]];length=max(len(v) for v in encoded)-1
                x=torch.full((len(encoded),length),tok.get_bos_token_id(),dtype=torch.long,device='mps');y=x.clone();mask=torch.zeros_like(x,dtype=torch.bool)
                for i,v in enumerate(encoded):
                    n=len(v)-1;x[i,:n]=torch.tensor(v[:-1]&65535,device='mps');y[i,:n]=torch.tensor(v[1:]&65535,device='mps');mask[i,:n]=torch.tensor((v[1:]>>16).astype(bool),device='mps')
                loss=model(x,y,reduction='none').reshape_as(y)
                scores.extend(((loss*mask).sum(1)/mask.sum(1)).tolist())
                del x,y,mask,loss
        out=[]
        for i,r in enumerate(rows):
            vals=scores[4*i:4*i+4];wins={k:vals[0]<v for k,v in zip(r['negatives'],vals[1:])}
            out.append(dict(id=r['id'],kind=r['kind'],positive_nll=vals[0],negative_nll=dict(zip(r['negatives'],vals[1:])),wins=wins,all_correct=all(wins.values())))
        details[split]=out
        def summary(xs):return dict(count=len(xs),positive_nll=sum(v['positive_nll'] for v in xs)/len(xs),all_correct=sum(v['all_correct'] for v in xs)/len(xs),wins={k:sum(v['wins'][k] for v in xs)/len(xs) for k in ('character','object','goal')})
        summaries[split]=summary(out);summaries[split]['families']={k:summary([v for v in out if v['kind']==k]) for k in KINDS if any(v['kind']==k for v in out)}
    rows=[r for s in ('combinations','arrangements') for k in KINDS for r in [v for v in data[s] if v['kind']==k][:1]]
    if smoke:rows=rows[:1]
    completions=generate(model,tok,[r['prompt'] for r in rows],8 if smoke else 64)
    return dict(broad=broad,summary=summaries,preferences=details,short_stories=[dict(id=r['id'],kind=r['kind'],prompt=r['prompt'],reference=r['completion'],completion=c) for r,c in zip(rows,completions,strict=True)])
