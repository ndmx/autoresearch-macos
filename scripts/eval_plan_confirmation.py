"""Fresh-process frozen parent/final-adapter evaluation with token-interval cleanup."""
import argparse,hashlib,importlib.metadata,json,re,resource,shutil,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
from tracker_guided_writer import deliver

def main():
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM,StoppingCriteria,StoppingCriteriaList
 from peft import PeftModel
 ap=argparse.ArgumentParser();ap.add_argument('--arm',choices=['parent','adapter'],required=True);arm=ap.parse_args().arm;p=ROOT/f'docs/records/plan-confirmation-{arm}-evaluation.json';assert not p.exists()
 datafile=ROOT/'docs/records/plan-confirmation-data.json';data=json.loads(datafile.read_text());pack=ROOT/'data/smollm2-reference-v1';manifest=json.loads((pack/'download.json').read_text())
 for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256']
 training=None
 if arm=='adapter':
  training=json.loads((ROOT/'docs/records/plan-sft-seed42-pilot.json').read_text());assert training['status']=='completed' and training['data_sha256']==file_digest(ROOT/'docs/records/plan-sft-data.json')
  adapter=ROOT/'runs'/training['run']/'adapter';assert file_digest(adapter/'adapter_model.safetensors')==training['adapter_file_sha256']
 run=ROOT/'runs'/('plan-confirmation-eval-'+arm+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir();hashes={}
 for src,name in [(Path(__file__),'source.py'),(datafile,'data.json'),(ROOT/'docs/PLAN_SFT_CONFIRMATION.md','protocol.md'),(ROOT/'scripts/tracker_guided_writer.py','engine.py')]:shutil.copy2(src,run/name);hashes[name]=file_digest(run/name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 start=time.monotonic();sw=swap();memory=[];rows=[];meta=dict(status='running',arm=arm,run=run.name,data_sha256=file_digest(datafile),artifact_sha256=hashes,manifest=manifest,adapter_sha256=training['adapter_file_sha256'] if training else None,swap_before=sw,memory=memory,rows=rows,environment={k:importlib.metadata.version(k) for k in ['torch','transformers','peft']})
 def sample():
  torch.mps.synchronize();m=dict(driver=torch.mps.driver_allocated_memory(),tensor=torch.mps.current_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(m)
  assert m['driver']<=11*2**30 and m['rss']<=8*2**30 and m['swap']-sw<=128*2**20 and time.monotonic()-start<900
 def fingerprint(model):
  h=hashlib.sha256()
  for n,v in model.named_parameters():h.update(n.encode());h.update(v.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 atomic_json(run/'run.json',meta)
 try:
  torch.set_num_threads(4);tok=AutoTokenizer.from_pretrained(pack,local_files_only=True);model=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa')
  if training:model=PeftModel.from_pretrained(model,adapter,local_files_only=True)
  model.eval();torch.mps.empty_cache();sample();meta['weights_before']=fingerprint(model)
  with torch.inference_mode():
   for row in data['evaluation']+data['retention']:
    msgs=[dict(role='system',content=row['system']),dict(role='user',content=row['prompt'])];ids=tok.apply_chat_template(msgs,tokenize=True,add_generation_prompt=True);x=torch.tensor([ids],device='mps')
    class Cleanup(StoppingCriteria):
     def __call__(self,input_ids,scores,**kwargs):
      if (input_ids.shape[-1]-len(ids))%8==0:sample();torch.mps.empty_cache();sample()
      return False
    y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,max_new_tokens=96,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id,use_cache=True,stopping_criteria=StoppingCriteriaList([Cleanup()]));new=y[0,len(ids):].tolist();del x,y
    out=dict(id=row['id'],kind=row['kind'],completion=tok.decode(new,skip_special_tokens=True),token_ids=new,hit_token_limit=len(new)==96 and new[-1]!=tok.eos_token_id)
    if row['kind']=='task':out['delivery']=deliver(row['case'],out['completion'])
    rows.append(out);atomic_json(run/'outputs.json',rows);sample();torch.mps.empty_cache();sample()
    if len(rows)%8==0:print(arm,len(rows),flush=True)
  meta['weights_after']=fingerprint(model);assert meta['weights_before']==meta['weights_after'];meta.update(status='completed',seconds=time.monotonic()-start,outputs_sha256=file_digest(run/'outputs.json'));atomic_json(run/'run.json',meta);atomic_json(p,meta);print('COMPLETE',arm,flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta);atomic_json(p,meta);raise
if __name__=='__main__':main()
