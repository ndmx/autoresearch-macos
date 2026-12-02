"""One frozen stage per fresh process; independent chat contexts, unchanged weights."""
import argparse,hashlib,importlib.metadata,json,re,resource,shutil,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from tracker_guided_writer import track,plan,deliver
from writer_prompts import system_prompt

def record_name(stage):
 return 'critic-writer-cache-draft.json' if stage=='draft' else f'critic-writer-lowmem-{stage}.json'

def main():
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM,StoppingCriteria,StoppingCriteriaList
 ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['critic','revision'],required=True);ap.add_argument('--smoke',action='store_true');args=ap.parse_args();stage=args.stage
 assert not args.smoke or stage=='critic'
 suffix=stage+'-smoke' if args.smoke else stage
 output=ROOT/f'docs/records/critic-writer-lowmem-{suffix}.json';assert not output.exists()
 datafile=ROOT/'docs/records/critic-writer-data.json';rows=json.loads(datafile.read_text())['cases'];deps={}
 for label in (['draft'] if stage=='critic' else ['draft','critic'] if stage=='revision' else []):
  p=ROOT/'docs/records'/record_name(label);v=json.loads(p.read_text());assert v['status']=='completed' and v['data_sha256']==file_digest(datafile)
  assert file_digest(ROOT/'runs'/v['run']/'outputs.json')==v['outputs_sha256'];deps[label]=v
 pack=ROOT/'data/smollm2-reference-v1';manifest=json.loads((pack/'download.json').read_text())
 for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256']
 run=ROOT/'runs'/('critic-writer-lowmem-'+suffix+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 hashes={}
 for src,name in [(Path(__file__),'source.py'),(datafile,'data.json'),(ROOT/'scripts/writer_prompts.py','prompts.py'),(ROOT/'scripts/tracker_guided_writer.py','engine.py'),(ROOT/'scripts/build_critic_writer.py','builder.py'),(ROOT/'docs/CRITIC_WRITER_LOWMEM.md','protocol.md')]:shutil.copy2(src,run/name);hashes[name]=file_digest(run/name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 start=time.monotonic();sw=swap();memory=[];out=[]
 meta=dict(driver_cap_gib=11,rss_cap_gib=8,swap_growth_cap_mib=128,cleanup_every_tokens=8,smoke=args.smoke,status='running',stage=stage,run=run.name,data_sha256=file_digest(datafile),artifact_sha256=hashes,model_manifest=manifest,precision='float16',environment={k:importlib.metadata.version(k) for k in ['torch','transformers']},dependency_sha256={k:file_digest(ROOT/'docs/records'/record_name(k)) for k in deps},swap_before=sw,memory=memory,rows=out)
 def sample():
  torch.mps.synchronize();v=dict(driver=torch.mps.driver_allocated_memory(),tensor=torch.mps.current_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(v)
  assert v['driver']<=11*2**30 and v['rss']<=8*2**30 and v['swap']-sw<=128*2**20 and time.monotonic()-start<900
 def fingerprint(model):
  h=hashlib.sha256()
  for n,p in model.named_parameters():h.update(n.encode());h.update(p.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 atomic_json(run/'run.json',meta)
 try:
  torch.set_num_threads(4);tok=AutoTokenizer.from_pretrained(pack,local_files_only=True)
  model=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa');model.eval();torch.mps.empty_cache();sample();meta['weights_before']=fingerprint(model)
  with torch.inference_mode():
   for i,row in enumerate(rows):
    if args.smoke and i!=4:continue
    facts=row['story']+'\nVerified current facts: '+json.dumps(track(row))+'\nValid next actions, in order: '+json.dumps(plan(track(row)))
    instruction='\nWrite a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.'
    system=system_prompt('legacy');user=facts+instruction;limit=96
    if stage!='draft':
     draft=deps['draft']['rows'][i];assert draft['id']==row['id'];user=facts+'\nProposed continuation:\n'+draft['completion']
     if stage=='critic':
      system='Check a proposed story continuation against the supplied verified facts and valid next actions. Return PASS only if it expresses every action once, in order, with the correct actors and no extra actions. Otherwise identify specific contradictions, missing actions or extra actions in a short list. Check ownership, location and quantity. Do not rewrite the story.'
      user+='\nCheck this proposed continuation.';limit=192
     else:
      critic=deps['critic']['rows'][i];assert critic['id']==row['id']
      user+='\nReviewer feedback (may contain mistakes):\n'+critic['completion']+'\nRevise the proposed continuation once. Use the verified facts and valid next actions as authoritative; ignore incorrect feedback. If the original already follows the plan, preserve it. Return only the final continuation.'+instruction
    messages=[dict(role='system',content=system),dict(role='user',content=user)]
    prompt=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True);x=torch.tensor([prompt],device='mps');t=time.monotonic()
    class Cleanup(StoppingCriteria):
     def __call__(self,input_ids,scores,**kwargs):
      if (input_ids.shape[-1]-len(prompt))%8==0:
       sample();torch.mps.empty_cache();sample()
      return False
    y=model.generate(stopping_criteria=StoppingCriteriaList([Cleanup()]),input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,max_new_tokens=limit,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id,use_cache=True);new=y[0,len(prompt):].tolist();del x,y
    v=dict(id=row['id'],messages=messages,completion=tok.decode(new,skip_special_tokens=True),token_ids=new,seconds=time.monotonic()-t,hit_token_limit=len(new)==limit and new[-1]!=tok.eos_token_id)
    if stage!='critic':v['delivery']=deliver(row,v['completion'])
    out.append(v);atomic_json(run/'outputs.json',out);sample();torch.mps.empty_cache();sample()
    if (i+1)%4==0:print(stage,i+1,flush=True)
  meta['weights_after']=fingerprint(model);assert meta['weights_before']==meta['weights_after'];sample()
  meta.update(status='completed',seconds=time.monotonic()-start,swap_after=swap(),outputs_sha256=file_digest(run/'outputs.json'));atomic_json(run/'run.json',meta);atomic_json(output,meta);print('COMPLETE',stage,flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta);atomic_json(output,meta);raise
if __name__=='__main__':main()
