"""Serial frozen order/length/object checks; no model training."""
import argparse,json,sys,time,hashlib,shutil,resource,subprocess,re
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['order','length','objects'],required=True);stage=ap.parse_args().stage
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 from peft import PeftModel,set_peft_model_state_dict
 from safetensors.torch import load_file
 torch.set_num_threads(4);datafile=ROOT/'docs/records/smollm2-stress-data.json'
 previous={'length':'order','objects':'length'}.get(stage)
 if previous:
  prior=json.loads((ROOT/f'docs/records/smollm2-stress-{previous}.json').read_text());assert prior['status']=='completed' and prior['data_sha256']==file_digest(datafile)
 output=ROOT/f'docs/records/smollm2-stress-{stage}.json';assert not output.exists()
 run=ROOT/'runs'/('smollm2-stress-'+stage+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src,name in [(Path(__file__),'source.py'),(ROOT/'docs/SMOLLM2_STRESS.md','protocol.md'),(datafile,'data.json')]:shutil.copy2(src,run/name)
 rows=[r for case in json.loads(datafile.read_text())['stages'][stage] for r in case['rows']]
 pack=ROOT/'data/smollm2-reference-v1'
 for name,v in json.loads((pack/'download.json').read_text())['files'].items():assert file_digest(pack/name)==v['sha256']
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(1024**2 if m[2]=='M' else 1024**3)
 start=time.monotonic();sw=swap();memory=[]
 def sample():
  torch.mps.synchronize();x=dict(driver=torch.mps.driver_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(x)
  assert x['driver']<=8*1024**3 and x['rss']<=10*1024**3 and x['swap']-sw<=512*1024**2 and time.monotonic()-start<900
 def fingerprint(model):
  h=hashlib.sha256()
  for n,p in model.named_parameters():h.update(n.encode());h.update(p.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 meta=dict(status='running',run=run.name,stage=stage,data_sha256=file_digest(datafile),source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),seeds={},memory=memory,swap_before=sw)
 atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
 try:
  tok=AutoTokenizer.from_pretrained(pack,local_files_only=True)
  base=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa');model=None
  for seed in [42,43]:
   prior=json.loads((ROOT/f'docs/records/smollm2-lora-extend-seed{seed}-pilot.json').read_text());adapter=ROOT/'runs'/prior['run']/'adapter'
   assert file_digest(adapter/'adapter_model.safetensors')==prior['adapter_file_sha256']
   if model is None:model=PeftModel.from_pretrained(base,adapter,local_files_only=True)
   else:set_peft_model_state_dict(model,load_file(adapter/'adapter_model.safetensors'))
   model.eval();before=fingerprint(model);results=[]
   with torch.inference_mode():
    for i,row in enumerate(rows):
     prefix=tok.apply_chat_template([dict(role='system',content=row['system']),dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True);assert len(prefix)+24<=8192
     x=torch.tensor([prefix],device='mps');y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=24,do_sample=False,use_cache=True,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id);new=y[0,len(prefix):].tolist();del x,y
     results.append(dict(**row,completion=tok.decode(new,skip_special_tokens=True),token_ids=new,prompt_tokens=len(prefix)));sample()
     if (i+1)%16==0:atomic_json(run/f'seed{seed}.json',results);print(stage,seed,i+1,flush=True)
   after=fingerprint(model);assert before==after;atomic_json(run/f'seed{seed}.json',results)
   meta['seeds'][str(seed)]=dict(source_run=prior['run'],adapter_sha256=prior['adapter_file_sha256'],weights_before=before,weights_after=after,outputs_sha256=file_digest(run/f'seed{seed}.json'),outputs=results)
   atomic_json(run/'run.json',meta)
  meta.update(status='completed',seconds=time.monotonic()-start,swap_after=swap());atomic_json(run/'run.json',meta);atomic_json(output,meta);print('COMPLETED',stage,flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta);atomic_json(output,meta);raise
if __name__=='__main__':main()
