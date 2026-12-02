"""Use the saved small-model candidate locally; experimental, not a reliability claim."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest
from writer_prompts import system_prompt

def main():
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 from peft import PeftModel
 ap=argparse.ArgumentParser();ap.add_argument('prompt');ap.add_argument('--task',choices=['instruction','story'],default='instruction');ap.add_argument('--story-prompt',choices=['legacy','explicit'],default='legacy');ap.add_argument('--parent',action='store_true');ap.add_argument('--max-tokens',type=int,default=128);a=ap.parse_args();assert 1<=a.max_tokens<=256
 pack=ROOT/'data/smollm2-360m-instruct-v1';torch.set_num_threads(4)
 for name,v in json.loads((pack/'download.json').read_text())['files'].items():assert file_digest(pack/name)==v['sha256']
 tok=AutoTokenizer.from_pretrained(pack,local_files_only=True);model=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float32,device_map={'':'mps'},attn_implementation='sdpa')
 if not a.parent:
  r=json.loads((ROOT/'docs/records/small-sft-fp32-pilot.json').read_text());assert r['status']=='completed';c=r['checkpoints'][r['selected_step']];p=ROOT/'runs'/r['run']/c['path'];assert file_digest(p/'adapter_model.safetensors')==c['sha256'];model=PeftModel.from_pretrained(model,p,local_files_only=True)
 system=system_prompt(a.story_prompt) if a.task=='story' else 'Follow the instruction exactly.'
 ids=tok.apply_chat_template([dict(role='system',content=system),dict(role='user',content=a.prompt)],tokenize=True,add_generation_prompt=True);assert len(ids)+a.max_tokens<=2048
 model.eval()
 with torch.inference_mode():
  x=torch.tensor([ids],device='mps');y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,max_new_tokens=a.max_tokens,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id);print(tok.decode(y[0,len(ids):].tolist(),skip_special_tokens=True))
if __name__=='__main__':main()
