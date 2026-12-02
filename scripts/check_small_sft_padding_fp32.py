"""Verify causal right-padding equivalence on real supervised tokens on MPS."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 torch.set_num_threads(4);pack=ROOT/'data/smollm2-360m-instruct-v1';tok=AutoTokenizer.from_pretrained(pack,local_files_only=True);model=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float32,device_map={'':'mps'},attn_implementation='sdpa');model.eval();data=json.loads((ROOT/'docs/records/small-sft-data.json').read_text());rows=[next(r for r in data['development'] if r['kind']==k) for k in ['story','tracking','instruction']];checks=[]
 with torch.inference_mode():
  for r in rows:
   prefix=tok.apply_chat_template([dict(role='system',content=r['system']),dict(role='user',content=r['prompt'])],tokenize=True,add_generation_prompt=True);target=tok.encode(r['answer'],add_special_tokens=False)+[tok.eos_token_id];ids=prefix+target;labels=[-100]*len(prefix)+target
   a=model(input_ids=torch.tensor([ids],device='mps'),labels=torch.tensor([labels],device='mps'),use_cache=False)
   b=model(input_ids=torch.tensor([ids+[tok.eos_token_id]*(256-len(ids))],device='mps'),labels=torch.tensor([labels+[-100]*(256-len(ids))],device='mps'),use_cache=False)
   diff=(a.logits.float()-b.logits[:,:len(ids)].float()).abs().max().item();x=a.loss.item();y=b.loss.item();print(r['kind'], 'unpadded', x, 'padded',y,'diff',diff,flush=True);assert torch.isfinite(a.loss) and torch.isfinite(b.loss);assert abs(x-y)/max(x,.1)<.02 and diff<.25,(r['kind'],x,y,diff)
   checks.append(dict(kind=r['kind'],unpadded_nll=x,padded_nll=y,max_valid_logit_difference=diff));del a,b
 (ROOT/'docs/records/small-sft-padding-fp32-check.json').write_text(json.dumps(checks,indent=2)+'\n');print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
