"""Guarded original Qwen tool agent: interactive prompt or four-case integration smoke."""
import argparse,json,os,re,resource,shutil,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
from model_tools import Toolbox,ROOT,CATALOG
from tool_agent import run_agent
sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

CASES=[
 dict(id='calc-1',prompt='Use the calculator to compute (207-7)*6. Return the exact numeric answer as a string.',allowed=['calculator'],expected='1200'),
 dict(id='calc-2',prompt='Use the calculator to compute (73+19)*4-8. Return the exact numeric answer as a string.',allowed=['calculator'],expected='360'),
 dict(id='route-solver',prompt='Use route solve. Directed edges are [["S","T"],["T","Z"],["S","U"],["U","V"],["V","Z"]]. Start S, goal Z. Return the shortest route as comma-separated nodes.',allowed=['route'],expected='S,T,Z'),
 dict(id='route-feedback',prompt='Directed edges are [["S","T"],["T","Z"],["S","U"],["U","V"],["V","Z"]]. Start S, goal Z. Check proposed path ["S","U","V","Z"] using route check. If it is not shortest, propose and check a repair. Solver mode is disabled. Return the verified shortest route as comma-separated nodes.',allowed=['route'],expected='S,T,Z',allow_solver=False),
]

def main():
 p=argparse.ArgumentParser();group=p.add_mutually_exclusive_group(required=True);group.add_argument('--smoke',action='store_true');group.add_argument('--prompt');p.add_argument('--allowed',nargs='+',choices=list(CATALOG),default=list(CATALOG));p.add_argument('--db',type=Path,default=ROOT/'runs/model-tools/state.sqlite3');p.add_argument('--session',default='interactive');args=p.parse_args()
 import mlx.core as mx
 from mlx_lm import load,stream_generate
 from mlx_lm.sample_utils import make_sampler
 pack=ROOT/'data/qwen3-reasoning-mlx4-v1';manifest=json.loads((pack/'conversion.json').read_text())
 for n,v in manifest['files'].items():
  if file_digest(pack/n)!=v['sha256']:raise ValueError('Model hash mismatch')
 run=ROOT/'runs'/('model-tools-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));run.mkdir()
 for path in [Path(__file__),ROOT/'scripts/model_tools.py',ROOT/'scripts/tool_agent.py']:shutil.copy2(path,run/path.name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 start=time.monotonic();sw=swap();memory=[];out=[];meta=dict(status='running',purpose='Integration smoke, not an intelligence benchmark' if args.smoke else 'Interactive tool-assisted inference',manifest=manifest,source_sha256=file_digest(__file__),outputs=out,memory=memory,settings=dict(thinking=False,temperature=0,max_generation_tokens=384,max_calls=3,max_context=4096))
 def check():
  mx.synchronize();m=dict(active_peak_gib=mx.get_peak_memory()/2**30,live_plus_cache_gib=(mx.get_active_memory()+mx.get_cache_memory())/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-sw)/2**20);memory.append(m)
  if max(m['active_peak_gib'],m['live_plus_cache_gib'])>11 or m['rss_gib']>8 or m['swap_growth_mib']>128 or time.monotonic()-start>600:raise RuntimeError('Resource limit exceeded')
 try:
  mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20);model,tok=load(str(pack),tokenizer_config={'trust_remote_code':False});mx.clear_cache();check()
  def generate(messages):
   ids=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=False)
   if len(ids)+384>4096:raise ValueError('Context budget exceeded; no silent truncation')
   mx.random.seed(42);chunks=[]
   for response in stream_generate(model,tok,ids,max_tokens=384,sampler=make_sampler(temp=0)):
    chunks.append(response.text)
    if response.generation_tokens%8==0:check();mx.clear_cache()
   text=''.join(chunks);mx.clear_cache();check()
   if response.finish_reason=='length':raise ValueError('Model response hit generation limit')
   return text
  cases=CASES if args.smoke else [dict(id=args.session,prompt=args.prompt,allowed=args.allowed)]
  for case in cases:
   box=Toolbox(run/'state.sqlite3' if args.smoke else args.db,session=case['id'],split='development',suite=run.name,allowed=case['allowed'],allow_route_solver=case.get('allow_solver',True))
   try:
    result=run_agent(case['prompt'],generate,box)
    if 'expected' in case:
     result['correct']=result['answer']==case['expected']
     if not result['correct']:
      # Host records failures; this is not an extra capability given to the model.
      log=Toolbox(run/'state.sqlite3',session=case['id'],suite=run.name)
      log.dispatch(dict(tool='failure_collector',arguments=dict(prompt=case['prompt'],attempt=json.dumps(result),category=result['status'])));log.close()
    out.append(dict(id=case['id'],prompt=case['prompt'],**result));atomic_json(run/'run.json',meta);print(case['id'],result['status'],result['answer'],result['source'],flush=True)
   finally:box.close()
  meta['status']='completed'
 except BaseException as e:meta.update(status='failed',error=repr(e));raise
 finally:
  meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta);print('ARTIFACT',run/'run.json',flush=True)
  if args.smoke:
   rec=ROOT/'docs/records'/(run.name+'.json')
   atomic_json(rec,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),correct=sum(o.get('correct',False) for o in out),total=len(out)))
if __name__=='__main__':main()
