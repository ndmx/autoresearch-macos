"""Frozen direct-event parent/adapter evaluation, without retries or hidden fixes."""
import argparse,json,os,re,resource,shutil,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
from model_tools import ROOT,Toolbox
from direct_events import messages,parse_event,validate_sentence,run_direct
from native_final import extract_final
sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
class BudgetError(Exception):pass
class LoggedBox(Toolbox):
 def __init__(self,*a,**kw):super().__init__(*a,**kw);self.call_trace=[]
 def dispatch(self,request):
  response=super().dispatch(request);self.call_trace.append(dict(kind='tool',request=request,response=response));return response

def main():
 p=argparse.ArgumentParser();p.add_argument('--arm',choices=['parent','adapter'],required=True);p.add_argument('--split',choices=['development','heldout','stories','regression'],required=True);p.add_argument('--adapter',type=Path);a=p.parse_args();assert (a.arm=='adapter')==(a.adapter is not None)
 record=ROOT/f'docs/records/direct-events-{a.arm}-{a.split}.json';assert not record.exists(),'Record exists'
 data=ROOT/'data/direct-events-v1';manifest=json.loads((data/'manifest.json').read_text());assert file_digest(ROOT/'docs/DIRECT_EVENTS_PROTOCOL.md')==manifest['protocol_sha256'];assert file_digest(data/(a.split+'.json'))==manifest['files'][a.split+'.json'];rows=json.loads((data/(a.split+'.json')).read_text())
 if a.arm=='adapter':
  trained=json.loads((ROOT/'docs/records/direct-events-training-pilot.json').read_text());assert trained['status']=='completed';assert a.adapter.resolve()==(ROOT/trained['adapter']).resolve();assert file_digest(a.adapter/'adapters.safetensors')==trained['adapter_sha256']
 run=ROOT/'runs'/('direct-events-'+a.arm+'-'+a.split+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for f in [Path(__file__),ROOT/'scripts/direct_events.py',ROOT/'scripts/native_final.py',ROOT/'docs/DIRECT_EVENTS_PROTOCOL.md',data/(a.split+'.json'),data/'manifest.json']:shutil.copy2(f,run/f.name)
 import mlx.core as mx
 from mlx_lm import load,stream_generate
 from mlx_lm.sample_utils import make_sampler
 start=time.monotonic();outputs=[];memory=[]
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 initial=swap();meta=dict(status='running',run=run.name,arm=a.arm,split=a.split,source_sha256=file_digest(__file__),protocol_sha256=manifest['protocol_sha256'],data_sha256=file_digest(data/(a.split+'.json')),adapter_sha256=file_digest(a.adapter/'adapters.safetensors') if a.adapter else None,settings=dict(thinking=True,temperature=.6,top_p=.95,top_k=20,seed=42,max_response_tokens=4096,max_story_tokens=40960),outputs=outputs,memory=memory)
 def save():
  meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta);atomic_json(record,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json'),correct=sum(o.get('correct') is True for o in outputs),total=len(outputs)))
 def check():
  mx.synchronize();m=dict(active_gib=mx.get_peak_memory()/2**30,live_plus_cache_gib=(mx.get_active_memory()+mx.get_cache_memory())/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-initial)/2**20);memory.append(m)
  if max(m['active_gib'],m['live_plus_cache_gib'])>11 or m['rss_gib']>8 or m['swap_growth_mib']>128 or time.monotonic()-start>2100:raise RuntimeError('Resource cap; no retry')
 save()
 try:
  pack=ROOT/'data/qwen3-reasoning-mlx4-v1';model_manifest=json.loads((pack/'conversion.json').read_text())
  for f,v in model_manifest['files'].items():assert file_digest(pack/f)==v['sha256']
  meta['model_manifest']=model_manifest;mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20);model,tok=load(str(pack),tokenizer_config={'trust_remote_code':False},adapter_path=str(a.adapter) if a.adapter else None);check()
  for row in rows:
   generations=[];tokens=0;t0=time.monotonic()
   def generate(msgs):
    nonlocal tokens
    ids=tok.apply_chat_template(msgs,tokenize=True,add_generation_prompt=True,enable_thinking=True);budget=min(4096,40960-tokens)
    if budget<=0 or len(ids)+budget>8192:raise BudgetError('context_or_total_budget')
    mx.random.seed(42);chunks=[]
    for resp in stream_generate(model,tok,ids,max_tokens=budget,sampler=make_sampler(temp=.6,top_p=.95,top_k=20)):
     chunks.append(resp.text)
     if resp.generation_tokens%16==0:check();mx.clear_cache()
    text=''.join(chunks);tokens+=resp.generation_tokens;generations.append(dict(messages=msgs,text=text,tokens=resp.generation_tokens,finish_reason=resp.finish_reason));check();mx.clear_cache()
    if resp.finish_reason=='length':raise BudgetError('response_length')
    try:return extract_final(text,True)
    except ValueError as e:raise BudgetError(str(e))
   box=LoggedBox(run/'state.sqlite3',session=row['id'],suite='direct-events-v1',allowed=['world_state'])
   result={}
   try:
    try:
     if a.split=='stories':
      result=run_direct({k:row[k] for k in ['people','rooms','objects','sentences','question_object']},generate,box);result['correct']=result['answer']==row['expected']
     elif a.split=='regression':
      box.register_task(row['prompt']);answer=generate([dict(role='user',content=row['prompt'])]);result=dict(status='completed',answer=answer,correct=answer.strip()==row['expected'] if 'expected' in row else None)
     else:
      box.register_task(row['prompt']);text=generate(messages(row['sentence'],row['entities']));result=dict(status='invalid_event',text=text,correct=False)
      try:
       event=parse_event(text,row['entities']);result.update(status='completed',event=event,correct=event==row['event'],validation=validate_sentence(row['sentence'],event,row['entities']))
      except (ValueError,TypeError,KeyError) as e:result['error']=str(e)
    except BudgetError as e:result=dict(status=str(e),answer=None,correct=False,trace=box.call_trace)
    if a.split=='stories':
     applied=[e['request']['arguments']['events'][0] for e in box.call_trace if e['response']['ok'] and e['request']['arguments'].get('action')=='apply'];result['applied_events']=applied;result['all_events_correct']=applied==row['events']
    result.update(id=row['id'],tokens=tokens,seconds=time.monotonic()-t0,generation=generations);outputs.append(result);save();print(a.arm,a.split,row['id'],result['status'],result.get('correct'),tokens,flush=True)
   finally:box.close()
  meta['status']='completed';save()
 except BaseException as e:meta.update(status='failed',error=repr(e));save();raise
 print('ARTIFACT',run/'run.json',flush=True)
if __name__=='__main__':main()
