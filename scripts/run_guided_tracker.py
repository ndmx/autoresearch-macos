"""One frozen 60-task development comparison. No training or automatic retries."""
import json,os,re,resource,shutil,subprocess,sys,time,hashlib
from pathlib import Path
from datetime import datetime,timezone
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
from model_tools import ROOT,Toolbox
from tool_agent import run_agent
from guided_tracker_tasks import build
from guided_tracker import run_guided
from tool_eval_tasks import metrics
from model_tools import CATALOG
import copy
NEW_TRACKER=copy.deepcopy(CATALOG["world_state"])
OLD_TRACKER={"arguments":{"action":"init|apply|query","people":"init:list","rooms":"init:list","objects":"init:list","events":"apply:list of {action,subject,target}"},"effect":"simulator"}
sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
RECORD=ROOT/'docs/records/guided-tracker-v1.json'
PACK=ROOT/'data/guided-tracker-v1/tasks.json'
SOURCES=['scripts/run_guided_tracker.py','scripts/tool_eval_tasks.py','scripts/guided_tracker_tasks.py','scripts/guided_tracker.py','scripts/tool_agent.py','scripts/model_tools.py','lessons/mini_world.py','run_support.py']

def freeze():
 if PACK.exists():raise ValueError('Dataset already frozen')
 PACK.parent.mkdir();atomic_json(PACK,build())
 atomic_json(PACK.parent/'manifest.json',dict(tasks_sha256=file_digest(PACK),sources={n:file_digest(ROOT/n) for n in SOURCES},protocol_sha256=file_digest(ROOT/'docs/GUIDED_TRACKER_PROTOCOL.md')))
 print('Frozen 20 tasks and source/protocol hashes')

class BudgetError(Exception):pass

class LoggedToolbox(Toolbox):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs);self.call_trace=[]
 def dispatch(self,request):
  response=super().dispatch(request)
  self.call_trace.append(dict(kind='tool',request=request,response=response))
  return response


def main():
 if '--freeze' in sys.argv:freeze();return
 if RECORD.exists():raise ValueError('Comparison already attempted; no overwrite/retry')
 frozen=json.loads((PACK.parent/'manifest.json').read_text())
 assert file_digest(PACK)==frozen['tasks_sha256']
 for n,d in frozen['sources'].items():assert file_digest(ROOT/n)==d,n
 assert file_digest(ROOT/'docs/GUIDED_TRACKER_PROTOCOL.md')==frozen['protocol_sha256']
 rows=json.loads(PACK.read_text());manifest=json.loads((ROOT/'data/qwen3-reasoning-mlx4-v1/conversion.json').read_text())
 pack=ROOT/'data/qwen3-reasoning-mlx4-v1'
 for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256']
 run=ROOT/'runs'/('guided-tracker-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for n in SOURCES:
  dest=run/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,dest)
 shutil.copy2(PACK,run/'tasks.json');shutil.copy2(ROOT/'docs/GUIDED_TRACKER_PROTOCOL.md',run/'protocol.md');shutil.copy2(PACK.parent/'manifest.json',run/'frozen.json')
 atomic_json(RECORD,dict(status='running',run=run.name))
 import mlx.core as mx
 from mlx_lm import load,stream_generate
 from mlx_lm.sample_utils import make_sampler
 start=time.monotonic();outputs=[];memory=[]
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 initial_swap=swap()
 meta=dict(status='running',dataset=frozen,model_manifest=manifest,outputs=outputs,memory=memory,settings=dict(thinking=False,temperature=0,seed=42,guided_max_response_tokens=32,max_response_tokens=512,max_total_tokens=2048,max_context=4096,max_calls=3,max_seconds=1800))
 def check():
  mx.synchronize();m=dict(active_peak_gib=mx.get_peak_memory()/2**30,live_plus_cache_gib=(mx.get_active_memory()+mx.get_cache_memory())/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-initial_swap)/2**20);memory.append(m)
  if max(m['active_peak_gib'],m['live_plus_cache_gib'])>11 or m['rss_gib']>8 or m['swap_growth_mib']>128 or time.monotonic()-start>1800:raise RuntimeError('Resource cap reached; stop entire comparison')
 try:
  mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20);model,tok=load(str(pack),tokenizer_config={'trust_remote_code':False});check()
  for row in rows:
   for arm in ['generic_tracker_only','guided']:
    generation=[];tokens=0;t0=time.monotonic()
    def generate(messages):
     nonlocal tokens
     ids=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=False)
     budget=min(32 if arm=='guided' else 512,2048-tokens)
     if budget<=0 or len(ids)+budget>4096:raise BudgetError('context_or_total_budget')
     chunks=[];mx.random.seed(42)
     for response in stream_generate(model,tok,ids,max_tokens=budget,sampler=make_sampler(temp=0)):
      chunks.append(response.text)
      if response.generation_tokens%8==0:check();mx.clear_cache()
     text=''.join(chunks);tokens+=response.generation_tokens;generation.append(dict(messages=messages,text=text,tokens=response.generation_tokens,prompt_tokens=len(ids),finish_reason=response.finish_reason));check();mx.clear_cache()
     if response.finish_reason=='length':raise BudgetError('response_length')
     return text
    box=LoggedToolbox(run/'state.sqlite3',session=row['id']+'-'+arm,split='development',suite='guided-tracker-v1',allowed=['world_state'],allow_route_solver=arm!='checker')
    try:
     try:
      if arm=='guided':result=run_guided({k:row[k] for k in ['people','rooms','objects','sentences','question_object']},generate,box)
      else:result=run_agent(row['prompt'],generate,box,max_calls=3)
     except BudgetError as e:result=dict(status=str(e),answer=None,source='no_answer',trace=box.call_trace)
     if arm=='guided':
      selected=[e['event'] for e in result['trace'] if 'event' in e]
      result.update(correct=result['answer']==row['expected'],calls=len(box.call_trace),invalid_calls=sum(not e['response']['ok'] for e in box.call_trace),event_correct=sum(a==b for a,b in zip(selected,row['events'])),event_total=len(row['events']),all_events_correct=selected==row['events'])
     else:result.update(metrics(row,result))
     result.update(id=row['id'],category=row['category'],arm=arm,seconds=time.monotonic()-t0,tokens=tokens,generation=generation)
     outputs.append(result);atomic_json(run/'run.json',meta)
     print(row['id'],arm,result['status'],result['correct'],result['calls'],result['invalid_calls'],flush=True)
    finally:box.close()
  meta['status']='completed'
 except BaseException as e:meta.update(status='failed',error=repr(e));raise
 finally:
  meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta)
  atomic_json(RECORD,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),completed=len(outputs),dataset_sha256=frozen['tasks_sha256']))
  print('ARTIFACT',run/'run.json',flush=True)
if __name__=='__main__':main()
