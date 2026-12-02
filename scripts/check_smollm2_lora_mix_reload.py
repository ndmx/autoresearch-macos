"""Reload a completed adapter from disk and reproduce the first held-out answer."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,choices=[42,43],required=True);seed=ap.parse_args().seed
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from peft import PeftModel
    torch.set_num_threads(4)
    meta=json.loads((ROOT/f'docs/records/smollm2-lora-mix-seed{seed}-pilot.json').read_text());assert meta['status']=='completed'
    run=ROOT/'runs'/meta['run'];adapter=run/'adapter';assert file_digest(adapter/'adapter_model.safetensors')==meta['adapter_file_sha256']
    pack=ROOT/'data/smollm2-reference-v1';tok=AutoTokenizer.from_pretrained(pack,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa')
    model=PeftModel.from_pretrained(model,adapter,local_files_only=True);model.eval()
    row=json.loads((run/'adapter_tracking.json').read_text())[0]
    ids=tok.apply_chat_template([dict(role='system',content=row['system']),dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True,return_tensors='pt').to('mps')
    with torch.inference_mode():out=model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),max_new_tokens=24,do_sample=False,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id,use_cache=True)
    new=out[0,ids.shape[1]:].tolist();assert new==row['token_ids']
    result=dict(run=meta['run'],adapter_sha256=meta['adapter_file_sha256'],source_sha256=file_digest(Path(__file__)),token_ids=new,completion=tok.decode(new,skip_special_tokens=True),reproduced=True,scope='one held-out answer after fresh disk reload')
    atomic_json(ROOT/f'docs/records/smollm2-lora-mix-seed{seed}-reload.json',result);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
