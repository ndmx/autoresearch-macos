"""Generate a tracked story with an opt-in writer and explicit fallback attribution."""
import argparse,json,sys,re,resource,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest
from tracker_guided_writer import track,plan,deliver
from writer_prompts import system_prompt
POLICY=ROOT/'docs/records/writer-prompt-policy.json'

def writer_config(writer):
 if writer=='small':
  run=json.loads((ROOT/'docs/records/small-state-pairs-pilot.json').read_text());assert run['status']=='completed'
  c=run['checkpoints'][run['selected_step']]
  return dict(pack=ROOT/'data/smollm2-360m-instruct-v1',adapter=ROOT/'runs'/run['run']/c['path'],sha256=c['sha256'],precision='float32',driver_gib=4,rss_gib=6)
 if writer=='parent-1.7b':
  return dict(pack=ROOT/'data/smollm2-reference-v1',adapter=None,sha256=None,precision='float16',driver_gib=11,rss_gib=8)
 if writer=='plan-1.7b':
  c=json.loads((ROOT/'docs/records/plan-confirmation-candidate.json').read_text());decision=ROOT/'docs/records/plan-confirmation-decision.json'
  assert c['status']=='passed_fresh_bounded_confirmation' and file_digest(decision)==c['confirmation_decision_sha256'],'Candidate confirmation mismatch'
  d=json.loads(decision.read_text());assert d['passes_gate'] and d['training']['adapter_sha256']==c['adapter_sha256'],'Candidate not confirmed'
  return dict(pack=ROOT/'data/smollm2-reference-v1',adapter=ROOT/c['adapter'],sha256=c['adapter_sha256'],precision='float16',driver_gib=11,rss_gib=8)
 raise ValueError('Unknown writer: '+writer)

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('case',type=Path)
 ap.add_argument('--writer',choices=['small','parent-1.7b','plan-1.7b'],default='small',help='Default: existing small writer; plan-1.7b opts into the confirmed adapter.')
 ap.add_argument('--prompt-version',choices=['legacy','explicit']);args=ap.parse_args()
 case=json.loads(args.case.read_text());state=track(case);actions=plan(state)
 # Larger candidate was confirmed with legacy instructions, independently of small-writer policy.
 version=args.prompt_version or ('legacy' if args.writer!='small' else json.loads(POLICY.read_text())['default'])
 cfg=writer_config(args.writer);pack=cfg['pack'];adapter=cfg['adapter']
 manifest=json.loads((pack/'download.json').read_text())
 for name,v in manifest['files'].items():assert file_digest(pack/name)==v['sha256'],'Model manifest mismatch: '+name
 if adapter is not None:assert file_digest(adapter/'adapter_model.safetensors')==cfg['sha256'],'Adapter checksum mismatch'
 user=case['story']+'\nVerified current facts: '+json.dumps(state)+'\nValid next actions, in order: '+json.dumps(actions)+'\nWrite a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.'
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM,StoppingCriteria,StoppingCriteriaList
 from peft import PeftModel
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 initial_swap=swap();memory=[]
 def check_memory():
  torch.mps.synchronize();v=dict(driver=torch.mps.driver_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap_growth=swap()-initial_swap);memory.append(v)
  assert v['driver']<=cfg['driver_gib']*2**30,'Driver memory cap exceeded'
  assert v['rss']<=cfg['rss_gib']*2**30,'Process memory cap exceeded'
  assert v['swap_growth']<=128*2**20,'Swap growth cap exceeded'
 torch.set_num_threads(4)
 tok=AutoTokenizer.from_pretrained(pack,local_files_only=True);ids=tok.apply_chat_template([dict(role='system',content=system_prompt(version)),dict(role='user',content=user)],tokenize=True,add_generation_prompt=True);assert len(ids)+96<=2048,'Input too long'
 model=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=getattr(torch,cfg['precision']),device_map={'':'mps'},attn_implementation='sdpa')
 if adapter is not None:model=PeftModel.from_pretrained(model,adapter,local_files_only=True)
 model.eval();torch.mps.empty_cache();check_memory()
 class Cleanup(StoppingCriteria):
  def __call__(self,input_ids,scores,**kwargs):
   if (input_ids.shape[-1]-len(ids))%8==0:check_memory();torch.mps.empty_cache();check_memory()
   return False
 with torch.inference_mode():
  x=torch.tensor([ids],device='mps');y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,max_new_tokens=96,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id,use_cache=True,stopping_criteria=StoppingCriteriaList([Cleanup()]));new=y[0,len(ids):].tolist();del x,y;check_memory();draft=tok.decode(new,skip_special_tokens=True)
 print(json.dumps(dict(writer=args.writer,model=manifest['repo'],precision=cfg['precision'],prompt_version=version,adapter_sha256=cfg['sha256'],draft=draft,state=state,plan=actions,delivery=deliver(case,draft),memory=dict(peak_driver_gib=max(v['driver'] for v in memory)/2**30,peak_rss_gib=max(v['rss'] for v in memory)/2**30,max_swap_growth_mib=max(v['swap_growth'] for v in memory)/2**20),hit_token_limit=len(new)==96 and new[-1]!=tok.eos_token_id),indent=2))
if __name__=='__main__':main()
