"""Fixed story-only evaluation for embedding precision comparison."""
import hashlib
import json
import torch
from document_data import load_pools,weighted_records,packed_batches
from story_scale_eval import PROMPTS,generate


def evaluate(model,tokenizer,base,extra,stories=True,smoke=False):
    model.eval();losses={};hashes={}
    with torch.inference_mode():
        for label,corpus,n in [('new_stories','story-scale-v1',65536),('pilot_stories','small-language-curriculum-v1',16384)]:
            pools,_=load_pools(base/'data'/corpus,'validation');stream=packed_batches(weighted_records({'stories':pools['stories']},{'stories':1},0),4,512);h=hashlib.sha256();values=[]
            for _ in range(1 if smoke else n//2048):
                x,y=next(stream);h.update(x.tobytes());h.update(y.tobytes());values.append(model(torch.tensor(x,device='mps'),torch.tensor(y,device='mps')).item())
            losses[label]=sum(values)/len(values);hashes[label]=h.hexdigest()
    prompts=PROMPTS+extra
    outputs=[dict(prompt=p,completion=c) for p,c in zip(prompts,generate(model,tokenizer,prompts,96))] if stories else []
    return dict(losses=losses,stream_hashes=hashes,stories=outputs)
