"""Full training/development fit for frozen revised adapters, with target-only NLL."""
import json,sys,time,hashlib,shutil,resource,subprocess,re
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from run_support import atomic_json,file_digest
from report_smollm2_lora import summarize
TARGET={'own_revisit','recipient_revisit','new_retriever','two_object_redrop'}
def main():
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 from peft import PeftModel,set_peft_model_state_dict
 from safetensors.torch import load_file
 torch.set_num_threads(4)
 output=ROOT/'docs/records/smollm2-fit-diagnostic.json';assert not output.exists()
 run=ROOT/'runs'/('smollm2-fit-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src,name in [(Path(__file__),'source.py'),(ROOT/'docs/SMOLLM2_NEXT_THREE.md','protocol.md'),(ROOT/'docs/records/smollm2-lora-mix-data.json','data.json')]:shutil.copy2(src,run/name)
 data=json.loads((run/'data.json').read_text());pack=ROOT/'data/smollm2-reference-v1'
 for name,v in json.loads((pack/'download.json').read_text())['files'].items():assert file_digest(pack/name)==v['sha256']
 start=time.monotonic();memory=[]
 def swap():
  s=subprocess.check_output(['sysctl','vm.swapusage'],text=True);m=re.search(r'used = ([\d.]+)([MG])',s);return float(m[1])*(1024**2 if m[2]=='M' else 1024**3)
 initialswap=swap()
 def sample():
  torch.mps.synchronize();x=dict(driver=torch.mps.driver_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(x)
  assert x['driver']<=8*1024**3 and x['rss']<=10*1024**3 and x['swap']-initialswap<=512*1024**2 and time.monotonic()-start<1800
 def fp(model):
  h=hashlib.sha256()
  for n,p in model.named_parameters():h.update(n.encode());h.update(p.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 meta=dict(run=run.name,status='running',data_sha256=file_digest(run/'data.json'),source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),seeds={},memory=memory)
 atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
 try:
  tok=AutoTokenizer.from_pretrained(pack,local_files_only=True)
  base=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa')
  model=None
  for seed in [42,43]:
   previous=json.loads((ROOT/f'docs/records/smollm2-lora-mix-seed{seed}-pilot.json').read_text());adapter=ROOT/'runs'/previous['run']/'adapter'
   assert file_digest(adapter/'adapter_model.safetensors')==previous['adapter_file_sha256']
   if model is None:model=PeftModel.from_pretrained(base,adapter,local_files_only=True)
   else:set_peft_model_state_dict(model,load_file(adapter/'adapter_model.safetensors'))
   model.eval();before=fp(model);seedout={}
   for split in ['train','evaluation']:
    rows=[]
    with torch.inference_mode():
     for i,row in enumerate(data[split]):
      prefix=tok.apply_chat_template([dict(role='system',content=row['system']),dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True)
      target=tok.encode(row['answer'],add_special_tokens=False)+[tok.eos_token_id]
      ids=torch.tensor([prefix+target],device='mps');labels=torch.tensor([[-100]*len(prefix)+target],device='mps')
      out=model(input_ids=ids,labels=labels,use_cache=False);loss=float(out.loss);assert torch.isfinite(out.loss).item();del out,ids,labels
      x=torch.tensor([prefix],device='mps');y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=24,do_sample=False,use_cache=True,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id);tokens=y[0,len(prefix):].tolist();del x,y
      rows.append(dict(**row,completion=tok.decode(tokens,skip_special_tokens=True),token_ids=tokens,nll=loss,target_tokens=len(target)));sample()
      if (i+1)%32==0:atomic_json(run/f'seed{seed}-{split}.json',rows);print(seed,split,i+1,flush=True)
    atomic_json(run/f'seed{seed}-{split}.json',rows)
    groups={}
    for group in ['all','original','targeted']:
     part=[r for r in rows if group=='all' or (r['category'] in TARGET)==(group=='targeted')];s=summarize(part)
     s.pop('scored');s['token_nll']=sum(r['nll']*r['target_tokens'] for r in part)/sum(r['target_tokens'] for r in part)
     s['by_category']={cat:dict(correct=summarize([r for r in part if r['category']==cat])['semantic'],total=sum(r['category']==cat for r in part)) for cat in sorted({r['category'] for r in part})}
     groups[group]=s
    seedout[split]=groups
   after=fp(model);assert before==after
   meta['seeds'][str(seed)]=dict(source_run=previous['run'],adapter_sha256=previous['adapter_file_sha256'],weights_before=before,weights_after=after,groups=seedout)
   # Verify repeated dev generations against preserved outputs; loss is newly measured.
   saved=json.loads((ROOT/'runs'/previous['run']/'adapter_tracking.json').read_text());fresh=json.loads((run/f'seed{seed}-evaluation.json').read_text());assert all(a['token_ids']==b['token_ids'] for a,b in zip(saved,fresh))
   atomic_json(run/'run.json',meta)
  meta.update(status='completed',seconds=time.monotonic()-start,swap_before=initialswap,swap_after=swap());atomic_json(run/'run.json',meta);atomic_json(output,meta)
  for seed,record in meta['seeds'].items():
   for split,g in record['groups'].items():print('RESULT',seed,split,{k:(v['semantic'],v['total'],v['token_nll']) for k,v in g.items()},flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta);atomic_json(output,meta);raise
if __name__=='__main__':main()
