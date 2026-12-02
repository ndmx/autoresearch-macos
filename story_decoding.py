"""Frozen nucleus inference and transparent repetition metrics."""
import hashlib
import re
import torch


def nucleus_distribution(logits,top_p=.9,temperature=1.):
    if not 0<top_p<=1 or temperature<=0:raise ValueError('Invalid sampling parameters')
    z=logits.detach().cpu().to(dtype=torch.float64)/temperature
    if z.ndim!=1 or not torch.isfinite(z).all():raise ValueError('Expected finite vector')
    probabilities=torch.softmax(z,dim=0)
    order=torch.argsort(probabilities,descending=True,stable=True)
    cumulative=probabilities[order].cumsum(0)
    n=len(order) if top_p==1 else min(int(torch.searchsorted(cumulative,torch.tensor(top_p,dtype=torch.float64)).item())+1,len(order))
    ids=order[:n];weights=probabilities[ids];return ids,weights/weights.sum()


def rng_for(seed,index):
    value=int.from_bytes(hashlib.sha256(f'decoding-v1:{seed}:{index}'.encode()).digest()[:8],'big')%(2**63)
    return torch.Generator(device='cpu').manual_seed(value)


def repetition(text):
    words=re.findall(r"[a-z]+(?:'[a-z]+)?",text.lower())
    grams=[tuple(words[i:i+4]) for i in range(max(0,len(words)-3))]
    return dict(words=len(words),fourgram_positions=len(grams),unique_fourgrams=len(set(grams)),repeat_fraction=(len(grams)-len(set(grams)))/len(grams) if grams else 0.)


def generate(model,tokenizer,prompts,mode,seed=None,limit=96,top_p=.9,temperature=1.):
    if mode not in ('greedy','nucleus'):raise ValueError(mode)
    if mode=='nucleus' and seed is None:raise ValueError('Sampling seed required')
    seq=[tokenizer.encode(p,prepend=tokenizer.get_bos_token_id()) for p in prompts]
    generated=[[] for _ in prompts];stops=[None]*len(prompts);done=[False]*len(prompts)
    generators=[rng_for(seed,i) for i in range(len(prompts))]
    device=next(model.parameters()).device
    with torch.inference_mode():
        for _ in range(limit):
            lengths=[len(s) for s in seq]
            x=torch.full((len(seq),max(lengths)),tokenizer.get_bos_token_id(),dtype=torch.long,device=device)
            for i,s in enumerate(seq):x[i,:len(s)]=torch.tensor(s,device=device)
            z=model(x)
            for i,n in enumerate(lengths):
                if done[i]:continue
                logits=z[i,n-1]
                if mode=='greedy':t=int(logits.argmax().item())
                else:
                    ids,prob=nucleus_distribution(logits,top_p,temperature)
                    t=int(ids[torch.multinomial(prob,1,generator=generators[i])].item())
                if t in (tokenizer.get_bos_token_id(),1):done[i]=True;stops[i]=t;continue
                generated[i].append(t);seq[i].append(t)
            del x,z
            if all(done):break
    return [dict(prompt=p,completion=tokenizer.decode(tokens),token_ids=tokens,stop_token=stop,stop_reason='cap' if stop is None else 'special_token',metrics=repetition(tokenizer.decode(tokens))) for p,tokens,stop in zip(prompts,generated,stops)]
