"""Fresh-process parent/selected-adapter final evaluation; no weight updates."""
import argparse,hashlib,importlib.metadata,json,re,resource,shutil,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from tracker_guided_writer import track,plan,deliver
from writer_prompts import system_prompt

def main():
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 from peft import PeftModel,set_peft_model_state_dict,get_peft_model_state_dict
 from safetensors.torch import load_file
 ap=argparse.ArgumentParser();ap.add_argument('--model',choices=['small','large'],required=True);label=ap.parse_args().model
 torch.set_num_threads(4);output=ROOT/f'docs/records/larger-writer-{label}-evaluation.json';assert not output.exists()
 training=json.loads((ROOT/'docs/records/small-state-pairs-pilot.json').read_text());assert training['status']=='completed'
 datafile=ROOT/'docs/records/larger-writer-data.json';data=json.loads(datafile.read_text());rows=data['cases']
 selected=training['checkpoints'][training['selected_step']];adapter=ROOT/'runs'/training['run']/selected['path'];assert file_digest(adapter/'adapter_model.safetensors')==selected['sha256']
 pack=ROOT/'data'/('smollm2-360m-instruct-v1' if label=='small' else 'smollm2-reference-v1')
 for name,v in json.loads((pack/'download.json').read_text())['files'].items():assert file_digest(pack/name)==v['sha256']
 run=ROOT/'runs'/('larger-writer-'+label+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src,name in [(Path(__file__),'source.py'),(datafile,'data.json'),(ROOT/'scripts/writer_prompts.py','prompts.py'),(ROOT/'scripts/tracker_guided_writer.py','engine.py'),(ROOT/'scripts/build_larger_writer.py','builder.py'),(ROOT/'docs/LARGER_WRITER_COMPARISON.md','protocol.md')]:shutil.copy2(src,run/name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(1024**2 if m[2]=='M' else 1024**3)
 start=time.monotonic();sw=swap();memory=[]
 meta=dict(model_label=label,model_manifest=json.loads((pack/'download.json').read_text()),precision='float32' if label=='small' else 'float16',prompts_sha256=file_digest(run/'prompts.py'),engine_sha256=file_digest(run/'engine.py'),environment={k:importlib.metadata.version(k) for k in ['torch','transformers','peft','accelerate']},status='running',run=run.name,training_run=training['run'],selected_step=training['selected_step'],adapter_sha256=selected['sha256'] if label=='small' else None,data_sha256=file_digest(datafile),source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),outputs={},memory=memory,swap_before=sw)
 def sample():
  torch.mps.synchronize();v=dict(driver=torch.mps.driver_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(v)
  assert v['driver']<=6*2**30 and v['rss']<=8*2**30 and v['swap']-sw<=128*2**20 and time.monotonic()-start<900
 def fingerprint(model):
  h=hashlib.sha256()
  for n,p in model.named_parameters():h.update(n.encode());h.update(p.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 atomic_json(run/'run.json',meta)
 try:
  tok=AutoTokenizer.from_pretrained(pack,local_files_only=True);base=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float32 if label=='small' else torch.float16,device_map={'':'mps'},attn_implementation='sdpa')
  model=PeftModel.from_pretrained(base,adapter,local_files_only=True) if label=='small' else base
  sample()
  for label in [label]:
   model.eval();before=fingerprint(model);outrows=[]
   with torch.inference_mode():
    for i,row in enumerate(rows):
     state=track(row);actions=plan(state);user=row['story']
     user+='\nVerified current facts: '+json.dumps(state)+'\nValid next actions, in order: '+json.dumps(actions)+'\nWrite a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.'
     system=system_prompt('legacy')
     prompt=tok.apply_chat_template([dict(role='system',content=system),dict(role='user',content=user)],tokenize=True,add_generation_prompt=True);limit=96
     x=torch.tensor([prompt],device='mps');y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,max_new_tokens=limit,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id,use_cache=True);new=y[0,len(prompt):].tolist();del x,y
     completion=tok.decode(new,skip_special_tokens=True);outrows.append(dict(row,system_prompt=system,prompt_used=user,completion=completion,token_ids=new,delivery=deliver(row,completion)));sample()
     if (i+1)%8==0:atomic_json(run/(label+'.json'),outrows);print(label,i+1,flush=True)
   after=fingerprint(model);assert before==after;atomic_json(run/(label+'.json'),outrows);meta['outputs'][label]=dict(rows=outrows,sha256=file_digest(run/(label+'.json')),weights_before=before,weights_after=after);atomic_json(run/'run.json',meta)
  meta.update(status='completed',seconds=time.monotonic()-start,swap_after=swap());atomic_json(run/'run.json',meta);atomic_json(output,meta);print('EVALUATION COMPLETE',flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta);atomic_json(output,meta);raise
if __name__=='__main__':main()
