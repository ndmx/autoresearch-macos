"""Step3: frozen fresh evaluation after both step2 training runs have completed."""
import json,sys,time,hashlib,shutil,resource,subprocess,re
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from run_support import atomic_json,file_digest
TARGET={'own_revisit','recipient_revisit','new_retriever','two_object_redrop'}
def main():
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 from peft import PeftModel,set_peft_model_state_dict
 from safetensors.torch import load_file
 for seed in [42,43]:assert json.loads((ROOT/f'docs/records/smollm2-lora-extend-seed{seed}-pilot.json').read_text())['status']=='completed'
 output=ROOT/'docs/records/smollm2-continuation-verification.json';assert not output.exists()
 torch.set_num_threads(4);run=ROOT/'runs'/('smollm2-confirm-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src,name in [(Path(__file__),'source.py'),(ROOT/'docs/SMOLLM2_NEXT_THREE.md','protocol.md'),(ROOT/'docs/records/smollm2-continuation-confirmation.json','confirmation.json'),(ROOT/'docs/records/smollm2-lora-mix-data.json','training.json')]:shutil.copy2(src,run/name)
 cases=json.loads((run/'confirmation.json').read_text());data=json.loads((run/'training.json').read_text());pack=ROOT/'data/smollm2-reference-v1'
 for name,v in json.loads((pack/'download.json').read_text())['files'].items():assert file_digest(pack/name)==v['sha256']
 def swap():
  s=subprocess.check_output(['sysctl','vm.swapusage'],text=True);m=re.search(r'used = ([\d.]+)([MG])',s);return float(m[1])*(1024**2 if m[2]=='M' else 1024**3)
 started=time.monotonic();initialswap=swap();memory=[]
 def sample():
  torch.mps.synchronize();x=dict(driver=torch.mps.driver_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(x)
  assert x['driver']<=8*1024**3 and x['rss']<=10*1024**3 and x['swap']-initialswap<=512*1024**2 and time.monotonic()-started<1800
 def fp(model):
  h=hashlib.sha256()
  for n,p in model.named_parameters():h.update(n.encode());h.update(p.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 meta=dict(status='running',run=run.name,source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),confirmation_sha256=file_digest(run/'confirmation.json'),training_sha256=file_digest(run/'training.json'),controls={},memory=memory,swap_before=initialswap)
 atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
 try:
  tok=AutoTokenizer.from_pretrained(pack,local_files_only=True)
  base=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa');model=None
  def evaluate(rows,label,limit,loss=False):
   results=[]
   with torch.inference_mode():
    for i,row in enumerate(rows):
     prefix=tok.apply_chat_template([dict(role='system',content=row['system']),dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True);extra={}
     if loss:
      target=tok.encode(row['answer'],add_special_tokens=False)+[tok.eos_token_id];ids=torch.tensor([prefix+target],device='mps');labels=torch.tensor([[-100]*len(prefix)+target],device='mps');out=model(input_ids=ids,labels=labels,use_cache=False);extra=dict(nll=float(out.loss),target_tokens=len(target));assert torch.isfinite(out.loss).item();del out,ids,labels
     x=torch.tensor([prefix],device='mps');y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=limit,do_sample=False,use_cache=True,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id);new=y[0,len(prefix):].tolist();del x,y
     results.append(dict(**row,**extra,completion=tok.decode(new,skip_special_tokens=True),token_ids=new));sample()
     if (i+1)%32==0:atomic_json(run/(label+'.json'),results);print(label,i+1,flush=True)
   atomic_json(run/(label+'.json'),results);print(label,'complete',flush=True)
  for seed in [42,43]:
   for kind,name in [('original','smollm2-lora-pilot.json' if seed==42 else 'smollm2-lora-seed43-pilot.json'),('revised',f'smollm2-lora-mix-seed{seed}-pilot.json'),('continued',f'smollm2-lora-extend-seed{seed}-pilot.json')]:
    prior=json.loads((ROOT/'docs/records'/name).read_text());adapter=ROOT/'runs'/prior['run']/'adapter';assert file_digest(adapter/'adapter_model.safetensors')==prior['adapter_file_sha256']
    if kind=='continued':assert prior['confirmation_sha256']==meta['confirmation_sha256']
    if model is None:model=PeftModel.from_pretrained(base,adapter,local_files_only=True)
    else:set_peft_model_state_dict(model,load_file(adapter/'adapter_model.safetensors'))
    model.eval();before=fp(model);label=f'seed{seed}-{kind}'
    evaluate(cases['questions'],label+'-fresh',24)
    if kind=='continued':
     evaluate([r for r in data['train'] if r['category'] in TARGET],label+'-train',24,True)
     evaluate(data['retention'],label+'-retention',96)
    after=fp(model);assert before==after;meta['controls'][label]=dict(source_run=prior['run'],adapter_sha256=prior['adapter_file_sha256'],weights_before=before,weights_after=after);atomic_json(run/'run.json',meta)
  meta.update(status='completed',seconds=time.monotonic()-started,swap_after=swap(),outputs_sha256={x.name:file_digest(x) for x in run.glob('seed*.json')});atomic_json(run/'run.json',meta);atomic_json(output,meta);print('COMPLETED',run,flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta);atomic_json(output,meta);raise
if __name__=='__main__':main()
