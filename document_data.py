"""Versioned intact-record sampling; no blank-line splitting or discarded tails."""
from collections import deque
import json
from pathlib import Path
import random

import numpy as np


def weighted_records(pools, weights, seed=42):
    """Deterministic deficit scheduling by emitted tokens, cycling each pool."""
    if set(pools)!=set(weights) or any(not p for p in pools.values()) or any(w<=0 for w in weights.values()):
        raise ValueError('Every weighted group needs a nonempty pool and positive weight')
    rng=random.Random(seed);orders={};positions={};emitted={k:0 for k in pools}
    for k in sorted(pools):
        orders[k]=list(range(len(pools[k])));rng.shuffle(orders[k]);positions[k]=0
    while True:
        k=min(sorted(pools),key=lambda k:emitted[k]/weights[k])
        if positions[k]==len(orders[k]):rng.shuffle(orders[k]);positions[k]=0
        record=pools[k][orders[k][positions[k]]];positions[k]+=1
        if len(record)==0:raise ValueError('Empty token record')
        emitted[k]+=len(record)
        yield k,record


def packed_batches(records,batch_size,context):
    """Continuous document stream, one-token overlap across rows and batches."""
    needed=batch_size*context+1;pending=deque();size=0;head=0
    while True:
        while size<needed:
            _,tokens=next(records);pending.append(tokens);size+=len(tokens)
        output=np.empty(needed,dtype=np.int64);pos=0
        # Consume B*T positions; the last token is shared with the next batch.
        remaining=needed-1
        while remaining:
            tokens=pending[0];n=min(remaining,len(tokens)-head)
            output[pos:pos+n]=tokens[head:head+n];pos+=n;head+=n;remaining-=n;size-=n
            if head==len(tokens):pending.popleft();head=0
        output[-1]=pending[0][head]
        yield output[:-1].reshape(batch_size,context),output[1:].reshape(batch_size,context)


def load_pools(corpus,split):
    info=json.loads((Path(corpus)/'manifest.json').read_text())
    pools={}
    for group in info['mixture_weights']:
        arr=np.load(Path(corpus)/f'{split}.{group}.tokens.npy',mmap_mode='r')
        offsets=np.load(Path(corpus)/f'{split}.{group}.offsets.npy',mmap_mode='r')
        pools[group]=[arr[a:b] for a,b in zip(offsets[:-1],offsets[1:])]
    return pools,info['mixture_weights']


def make_dataloader(tokenizer,B,T,split,buffer_size=1000):
    import torch
    import prepare
    source=Path(prepare.CUSTOM_CORPUS if split=='train' else prepare.CUSTOM_VALIDATION_CORPUS)
    pools,weights=load_pools(source.parent,'train' if split=='train' else 'validation')
    config=json.loads((Path(prepare.__file__).parent/'experiment.json').read_text())
    seed=config['seed'] if split=='train' else 0
    device='cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    for x,y in packed_batches(weighted_records(pools,weights,seed),B,T):
        yield torch.tensor(x,device=device),torch.tensor(y,device=device),1
