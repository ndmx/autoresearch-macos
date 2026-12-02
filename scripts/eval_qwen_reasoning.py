"""Resource-bounded Qwen thinking/direct comparison; no training or fallback."""
import argparse,importlib.metadata,json,re,resource,shutil,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from qwen_reasoning_data import score

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['thinking','direct'],required=True);ap.add_argument('--limit',type=int,default=24);ap.add_argument('--tag',required=True);ap.add_argument('--seconds',type=int,default=1800);args=ap.parse_args()
 assert 60<=args.seconds<=5400
 assert not (ROOT/f'docs/records/qwen-{args.tag}-{args.mode}.json').exists(),'Preserve completed record'
 assert 1<=args.limit<=24
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM,StoppingCriteria,StoppingCriteriaList
 pack=ROOT/'data/qwen3-reasoning-v1';manifest=json.loads((pack/'download.json').read_text())
 for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256']
 datafile=ROOT/'data/qwen-reasoning-tasks-v1/development.json';rows=json.loads(datafile.read_text())[:args.limit]
 run=ROOT/'runs'/('qwen-'+args.tag+'-'+args.mode+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src in [Path(__file__),ROOT/'scripts/qwen_reasoning_data.py',ROOT/'docs/QWEN_REASONING.md',datafile]:shutil.copy2(src,run/src.name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 started=time.monotonic();sw=swap();outputs=[];memory=[]
 meta=dict(status='running',run=run.name,mode=args.mode,manifest=manifest,data_sha256=file_digest(datafile),source_sha256=file_digest(__file__),protocol_sha256=file_digest(ROOT/'docs/QWEN_REASONING.md'),environment={n:importlib.metadata.version(n) for n in ['torch','transformers','peft','accelerate']},time_cap_seconds=args.seconds,generation=dict(seed=42,temperature=.6,top_p=.95,top_k=20,max_new_tokens=1536),outputs=outputs,memory=memory)
 def check():
  torch.mps.synchronize();m=dict(driver_gib=torch.mps.driver_allocated_memory()/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-sw)/2**20);memory.append(m)
  assert m['driver_gib']<=11,'Driver cap';assert m['rss_gib']<=8,'RSS cap';assert m['swap_growth_mib']<=128,'Swap cap';assert time.monotonic()-started<args.seconds,'Time cap'
 atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
 try:
  torch.set_num_threads(4);tok=AutoTokenizer.from_pretrained(pack,local_files_only=True,trust_remote_code=False)
  model=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,trust_remote_code=False,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa').eval()
  meta['parameters']=sum(p.numel() for p in model.parameters());torch.mps.empty_cache();check()
  for row in rows:
   torch.manual_seed(42)
   ids=tok.apply_chat_template([dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True,enable_thinking=args.mode=='thinking');x=torch.tensor([ids],device='mps');begin=time.monotonic()
   class Cleanup(StoppingCriteria):
    def __call__(self,input_ids,scores,**kwargs):
     if (input_ids.shape[-1]-len(ids))%8==0:check();torch.mps.empty_cache()
     if (input_ids.shape[-1]-len(ids))%256==0:print('PROGRESS',row['id'],input_ids.shape[-1]-len(ids),'tokens',flush=True)
     return False
   with torch.inference_mode():y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=True,temperature=.6,top_p=.95,top_k=20,max_new_tokens=1536,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id,stopping_criteria=StoppingCriteriaList([Cleanup()]))
   new=y[0,len(ids):].tolist();text=tok.decode(new,skip_special_tokens=True);out=dict(id=row['id'],family=row['family'],text=text,token_ids=new,tokens=len(new),seconds=time.monotonic()-begin,truncated=len(new)==1536 and new[-1]!=tok.eos_token_id,**score(row,text,args.mode=='thinking'));outputs.append(out);del x,y;torch.mps.empty_cache();check();atomic_json(run/'run.json',meta);print(row['id'],out['correct'],out['tokens'],round(out['seconds'],1),'sec',flush=True)
  meta.update(status='completed',seconds=time.monotonic()-started,correct=sum(o['correct'] for o in outputs),truncated=sum(o['truncated'] for o in outputs));atomic_json(run/'run.json',meta)
  atomic_json(ROOT/f'docs/records/qwen-{args.tag}-{args.mode}.json',dict(run=run.name,sha256=file_digest(run/'run.json'),status=meta['status'],correct=meta['correct'],total=len(outputs),truncated=meta['truncated'],seconds=meta['seconds'],peak_driver_gib=max(m['driver_gib'] for m in memory),peak_rss_gib=max(m['rss_gib'] for m in memory),positive_swap_growth_mib=max(0,*[m['swap_growth_mib'] for m in memory])))
  print('COMPLETE',meta['correct'],'/',len(outputs),flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e),seconds=time.monotonic()-started);atomic_json(run/'run.json',meta);raise
if __name__=='__main__':main()
