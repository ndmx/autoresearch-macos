"""Separate 4-bit MLX reasoning baseline with streaming resource checks."""
import os
os.environ.setdefault("TOKENIZERS_PARALLELISM","false")
import argparse,importlib.metadata,json,re,resource,shutil,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from qwen_reasoning_data import score

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['thinking','direct'],required=True);ap.add_argument('--limit',type=int,default=24);ap.add_argument('--tag',required=True);ap.add_argument('--max-tokens',type=int,default=1536);args=ap.parse_args();assert 1<=args.limit<=24 and 1<=args.max_tokens<=4096
 import mlx.core as mx
 from mlx_lm import load,stream_generate
 from mlx_lm.sample_utils import make_sampler
 pack=ROOT/'data/qwen3-reasoning-mlx4-v1';manifest=json.loads((pack/'conversion.json').read_text())
 for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256']
 record=ROOT/f'docs/records/qwen-mlx-{args.tag}-{args.mode}.json';assert not record.exists()
 datafile=ROOT/'data/qwen-reasoning-tasks-v1/development.json';rows=json.loads(datafile.read_text())[:args.limit]
 run=ROOT/'runs'/('qwen-mlx-'+args.tag+'-'+args.mode+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src in [Path(__file__),ROOT/'scripts/qwen_reasoning_data.py',ROOT/'docs/QWEN_REASONING.md',datafile]:shutil.copy2(src,run/src.name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 start=time.monotonic();sw=swap();outputs=[];memory=[]
 meta=dict(status='running',run=run.name,mode=args.mode,manifest=manifest,data_sha256=file_digest(datafile),source_sha256=file_digest(__file__),protocol_sha256=file_digest(ROOT/'docs/QWEN_REASONING.md'),environment={n:importlib.metadata.version(n) for n in ['mlx','mlx-lm','transformers']},generation=dict(seed=42,temperature=.6,top_p=.95,top_k=20,max_new_tokens=args.max_tokens),outputs=outputs,memory=memory)
 def check():
  mx.synchronize();m=dict(allocator_live_plus_cache_gib=(mx.get_active_memory()+mx.get_cache_memory())/2**30,peak_active_gib=mx.get_peak_memory()/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-sw)/2**20);memory.append(m)
  assert m['allocator_live_plus_cache_gib']<=11 and m['peak_active_gib']<=11,'MLX allocator cap';assert m['rss_gib']<=8,'RSS cap';assert m['swap_growth_mib']<=128,'Swap cap';assert time.monotonic()-start<1800,'Time cap'
 def finish():
  meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta);atomic_json(record,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),correct=sum(o['correct'] for o in outputs),total=len(outputs),truncated=sum(o['truncated'] for o in outputs),seconds=meta['seconds'],error=meta.get('error')))
 atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
 try:
  mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20)
  model,tok=load(str(pack),tokenizer_config={'trust_remote_code':False});mx.clear_cache();check()
  for row in rows:
   mx.random.seed(42);ids=tok.apply_chat_template([dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True,enable_thinking=args.mode=='thinking');begin=time.monotonic();chunks=[];tokens=[]
   for response in stream_generate(model,tok,ids,max_tokens=args.max_tokens,sampler=make_sampler(temp=.6,top_p=.95,top_k=20)):
    chunks.append(response.text);tokens.append(response.token)
    if response.generation_tokens%8==0:
     try:check();mx.clear_cache()
     except BaseException:
      meta['interrupted_generation']=dict(id=row['id'],text=''.join(chunks),tokens=len(tokens));raise
    if response.generation_tokens%512==0:print('PROGRESS',row['id'],response.generation_tokens,'tokens',flush=True)
   text=''.join(chunks);out=dict(id=row['id'],family=row['family'],text=text,token_ids=tokens,tokens=response.generation_tokens,seconds=time.monotonic()-begin,truncated=response.finish_reason=='length',**score(row,text,args.mode=='thinking'));outputs.append(out);mx.clear_cache();check();atomic_json(run/'run.json',meta);print(row['id'],out['correct'],out['tokens'],round(out['seconds'],1),'sec',flush=True)
  meta['status']='completed';finish();print('COMPLETE',sum(o['correct'] for o in outputs),'/',len(outputs),flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));finish();raise
if __name__=='__main__':main()
