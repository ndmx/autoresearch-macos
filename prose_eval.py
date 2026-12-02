"""Common prose validation and fresh plus old prompts for the size comparison."""
import hashlib
import torch
from document_data import load_pools,weighted_records,packed_batches
from story_scale_eval import generate,PROMPTS


def evaluate(model,tok,base,config,stories=True,smoke=False):
    model.eval();losses={};hashes={}
    with torch.inference_mode():
        for name,corpus,n in [('new_stories','story-scale-v1',65536),('pilot_stories','small-language-curriculum-v1',16384)]:
            pools,_=load_pools(base/'data'/corpus,'validation');stream=packed_batches(weighted_records({'stories':pools['stories']},{'stories':1},0),4,512);values=[];h=hashlib.sha256()
            for _ in range(1 if smoke else n//2048):
                x,y=next(stream);h.update(x.tobytes());h.update(y.tobytes());values.append(model(torch.tensor(x,device='mps'),torch.tensor(y,device='mps')).item())
            losses[name]=sum(values)/len(values);hashes[name]=h.hexdigest()
    prompts=config['fresh_prompts']+PROMPTS
    if smoke:prompts=prompts[:1]
    outputs=generate(model,tok,prompts,8 if smoke else 96) if stories else []
    return dict(losses=losses,stream_hashes=hashes,stories=[dict(prompt=p,completion=c,category='fresh' if i<len(config['fresh_prompts']) else 'old') for i,(p,c) in enumerate(zip(prompts,outputs))])
