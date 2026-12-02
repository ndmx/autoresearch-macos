"""Replay eight timed-out events once with twice the response budget."""
import json,hashlib,time,re,resource,subprocess,sys,shutil
from pathlib import Path
from datetime import datetime,timezone
from model_tools import ROOT
sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
REC=ROOT/'docs/records/tracker-budget-diagnostic-v1.json'

def score(text,expected,thinking):
 if thinking:
  if '</think>' not in text:return dict(status='unfinished_thinking',correct=False)
  text=text.rsplit('</think>',1)[1].strip()
 try:value=json.loads(text)
 except ValueError:return dict(status='invalid_json',correct=False)
 valid=isinstance(value,dict) and set(value)=={'choice'} and type(value['choice']) is int
 return dict(status='valid' if valid else 'invalid_choice_type',correct=valid and value['choice']==expected,value=value)

def main():
 if REC.exists():raise ValueError('Diagnostic already exists; no overwrite')
 prior=json.loads((ROOT/'docs/records/native-tracker-v1.json').read_text());path=ROOT/'runs'/prior['run'];assert file_digest(path/'run.json')==prior['sha256']
 old=json.loads((path/'run.json').read_text());tasks={r['id']:r for r in json.loads((path/'tasks.json').read_text())}
 cases=[]
 for o in [x for x in old['outputs'] if x['arm']=='guided_think' and x['status']=='response_length']:
  step=len(o['generation'])-1;gen=o['generation'][-1];payload=json.loads(gen['messages'][-1]['content']);target=tasks[o['id']]['events'][step]
  indices=[int(k) for k,v in payload['options'].items() if v==target]
  cases.append(dict(id=o['id'],step=step,messages=gen['messages'],expected=indices[0] if indices else -1,target_present=bool(indices),original=gen['text'],sentence=payload['sentence'],expected_event=target))
 assert len(cases)==8
 run=ROOT/'runs'/('tracker-budget-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir();shutil.copy2(__file__,run/'diagnose_tracker_budget.py');shutil.copy2(ROOT/'docs/TRACKER_BUDGET_PROTOCOL.md',run/'protocol.md');atomic_json(run/'cases.json',cases)
 meta=dict(status='running',purpose='Replay diagnosis, not a fresh accuracy benchmark',source_sha256=file_digest(__file__),protocol_sha256=file_digest(run/'protocol.md'),case_sha256=file_digest(run/'cases.json'),prior=prior,outputs=[],memory=[])
 atomic_json(REC,dict(status='running',run=run.name))
 import mlx.core as mx
 from mlx_lm import load,stream_generate
 from mlx_lm.sample_utils import make_sampler
 from transformers import AutoTokenizer
 start=time.monotonic()
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 initial=swap()
 def check():
  mx.synchronize();m=dict(active_gib=mx.get_peak_memory()/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-initial)/2**20);meta['memory'].append(m)
  if m['active_gib']>11 or (mx.get_active_memory()+mx.get_cache_memory())>11*2**30 or m['rss_gib']>8 or m['swap_growth_mib']>128 or time.monotonic()-start>1200:raise RuntimeError('Resource cap')
 try:
  pack=ROOT/'data/qwen3-reasoning-mlx4-v1';manifest=json.loads((pack/'conversion.json').read_text())
  for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256'],n
  mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20);model,tok=load(str(pack),tokenizer_config={'trust_remote_code':False});original=AutoTokenizer.from_pretrained(str(ROOT/'data/qwen3-reasoning-v1'),trust_remote_code=False)
  meta['model_files_verified']=True;meta['template_checks']=[]
  for case in cases:
   for thinking in [False,True]:
    ids=tok.apply_chat_template(case['messages'],tokenize=True,add_generation_prompt=True,enable_thinking=thinking)
    ids_original=original.apply_chat_template(case['messages'],tokenize=True,add_generation_prompt=True,enable_thinking=thinking)
    rendered=tok.apply_chat_template(case['messages'],tokenize=False,add_generation_prompt=True,enable_thinking=thinking)
    assert ids==ids_original and ids==tok.encode(rendered,add_special_tokens=False)
    meta['template_checks'].append(dict(id=case['id'],thinking=thinking,prompt_tokens=len(ids),rendered=rendered))
  arms=[('thinking_4096',True,dict(temp=.6,top_p=.95,top_k=20))]
  for case in cases:
   for arm,thinking,sampling in arms:
    ids=tok.apply_chat_template(case['messages'],tokenize=True,add_generation_prompt=True,enable_thinking=thinking);assert len(ids)+4096<=8192
    mx.random.seed(42);chunks=[];t0=time.monotonic();time_at_2048=None
    for response in stream_generate(model,tok,ids,max_tokens=4096,sampler=make_sampler(**sampling)):
     chunks.append(response.text)
     if response.generation_tokens==2048:time_at_2048=time.monotonic()-t0
     if response.generation_tokens%16==0:check();mx.clear_cache()
    output=''.join(chunks);check();mx.clear_cache();result=score(output,case['expected'],thinking)
    row=dict(id=case['id'],arm=arm,sampling=sampling,thinking=thinking,output=output,tokens=response.generation_tokens,finish_reason=response.finish_reason,seconds=time.monotonic()-t0,**result)
    row.update(prefix_matches_previous=output.startswith(case['original']),seconds_at_2048=time_at_2048,extra_seconds=None if time_at_2048 is None else row['seconds']-time_at_2048,target_present=case['target_present'])
    meta['outputs'].append(row);atomic_json(run/'run.json',meta);print(case['id'],arm,result['status'],result['correct'],response.generation_tokens,flush=True)
  meta['status']='completed'
 except BaseException as e:meta.update(status='failed',error=repr(e));raise
 finally:
  meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta);atomic_json(REC,dict(status=meta['status'],run=run.name,sha256=file_digest(run/'run.json')));print('ARTIFACT',run/'run.json',flush=True)
if __name__=='__main__':main()
