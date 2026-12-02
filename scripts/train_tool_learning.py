"""One-pass guarded QLoRA for checked tool trajectories and preservation. Smoke is never continued."""
import os
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
import argparse,hashlib,importlib.metadata,json,random,re,resource,shutil,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

from tool_learning import encode

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['smoke','pilot'],required=True);args=ap.parse_args()
 import numpy as np
 import mlx.core as mx
 import mlx.nn as nn
 import mlx.optimizers as optim
 from mlx.utils import tree_flatten,tree_map
 from mlx_lm import load
 from mlx_lm.tuner.utils import linear_to_lora_layers
 from mlx_lm.tuner.trainer import grad_checkpoint
 pack=ROOT/'data/qwen3-reasoning-mlx4-v1';manifest=json.loads((pack/'conversion.json').read_text())
 for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256']
 datafile=ROOT/'data/tool-learning-v1/train.json';data=json.loads(datafile.read_text());assert len(data)==352
 data_record=json.loads((ROOT/'data/tool-learning-v1/manifest.json').read_text());assert data_record['files']['train.json']==file_digest(datafile) and data_record['protocol_sha256']==file_digest(ROOT/'docs/TOOL_LEARNING_PROTOCOL.md')
 for n,h in data_record['files'].items():assert file_digest(ROOT/'data/tool-learning-v1'/n)==h
 parent=json.loads((ROOT/'docs/records/direct-events-results.json').read_text());assert all(parent['gates'].values())
 parent_path=ROOT/parent['training']['adapter']/'adapters.safetensors';assert file_digest(parent_path)==parent['training']['adapter_sha256']
 record=ROOT/f'docs/records/tool-learning-training-{args.phase}.json';assert not record.exists()
 if args.phase=='pilot':
  smoke=json.loads((ROOT/'docs/records/tool-learning-training-smoke.json').read_text());assert smoke['status']=='completed' and smoke['data_sha256']==file_digest(datafile)
 run=ROOT/'runs'/('tool-learning-'+args.phase+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src in [Path(__file__),datafile,ROOT/'docs/TOOL_LEARNING_PROTOCOL.md',ROOT/'scripts/tool_learning.py',ROOT/'scripts/tool_learning_data.py',ROOT/'data/tool-learning-v1/manifest.json']:shutil.copy2(src,run/src.name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 start=time.monotonic();initial=swap();memory=[];losses=[]
 meta=dict(status='running',phase=args.phase,run=run.name,source_sha256=file_digest(__file__),protocol_sha256=file_digest(ROOT/'docs/TOOL_LEARNING_PROTOCOL.md'),data_sha256=file_digest(datafile),manifest=manifest,seed=42,environment={n:importlib.metadata.version(n) for n in ['mlx','mlx-lm','transformers']},memory=memory,losses=losses)
 def check(phase):
  mx.synchronize();m=dict(phase=phase,allocator_live_plus_cache_gib=(mx.get_active_memory()+mx.get_cache_memory())/2**30,peak_active_gib=mx.get_peak_memory()/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-initial)/2**20);memory.append(m)
  assert max(m['allocator_live_plus_cache_gib'],m['peak_active_gib'])<=11,'Allocator cap';assert m['rss_gib']<=8,'RSS cap';assert m['swap_growth_mib']<=128,'Swap cap';assert time.monotonic()-start<(300 if args.phase=='smoke' else 2700),'Time cap'
 def fingerprint(model,adapters):
  h=hashlib.sha256()
  for n,v in tree_flatten(model.parameters()):
   if ('lora_' in n)==adapters:h.update(n.encode());h.update(np.asarray(v).tobytes())
  return h.hexdigest()
 def save_meta():
  meta['seconds']=time.monotonic()-start;atomic_json(run/'run.json',meta);atomic_json(record,meta)
 save_meta();print('RUN',run,flush=True)
 try:
  mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20);mx.random.seed(42)
  model,tok=load(str(pack),tokenizer_config={'trust_remote_code':False});model.freeze()
  config=dict(fine_tune_type='lora',num_layers=28,lora_parameters=dict(rank=8,scale=2.,dropout=.05,keys=['self_attn.q_proj','self_attn.v_proj']))
  linear_to_lora_layers(model,28,config['lora_parameters']);mx.eval(model.parameters())
  starting_weights=mx.load(str(parent_path));model.load_weights(list(starting_weights.items()),strict=False);mx.eval(model.parameters())
  assert set(starting_weights)==set(dict(tree_flatten(model.trainable_parameters()))) and all(bool(mx.array_equal(dict(tree_flatten(model.trainable_parameters()))[n],v)) for n,v in starting_weights.items())
  meta['parent_adapter_sha256']=file_digest(parent_path);del starting_weights
  trainable=tree_flatten(model.trainable_parameters());assert trainable and all('lora_' in n and v.dtype==mx.float32 for n,v in trainable)
  meta['trainable_parameters']=sum(v.size for n,v in trainable);meta['base_before']=fingerprint(model,False);meta['adapter_before']=fingerprint(model,True);mx.clear_cache();check('loaded')
  encoded=[encode(tok,r) for r in data];meta['max_training_tokens']=max(len(ids) for ids,_ in encoded);assert meta['max_training_tokens']<=1536,'No truncation allowed'
  for row,(ids,offset) in zip(data,encoded):assert 0<offset<len(ids) and ids[-1]==tok.eos_token_id
  grad_checkpoint(model.layers[0]);model.train();optimizer=optim.AdamW(learning_rate=1e-5,weight_decay=.01)
  def loss(model,x,y,offset):
   logits=model(x)[:,offset-1:,:].astype(mx.float32)
   return nn.losses.cross_entropy(logits,y[:,offset-1:],reduction='mean')
  value_grad=nn.value_and_grad(model,loss)
  order=[]
  for epoch in range(1):
   epoch_order=list(range(len(data)));random.Random(42+epoch).shuffle(epoch_order);order.extend(epoch_order)
  updates=2 if args.phase=='smoke' else (len(order)+3)//4
  for step in range(updates):
   accumulated=None;step_loss=0.
   batch_count=4 if args.phase=='smoke' else min(4,len(order)-step*4)
   for micro in range(batch_count):
    idx=max(range(len(encoded)),key=lambda i:len(encoded[i][0])) if args.phase=='smoke' else order[step*4+micro]
    ids,offset=encoded[idx];x=mx.array([ids[:-1]]);y=mx.array([ids[1:]])
    l,grads=value_grad(model,x,y,offset);mx.eval(l,grads);assert bool(mx.isfinite(l));assert all(bool(mx.all(mx.isfinite(v))) for _,v in tree_flatten(grads))
    step_loss+=float(l)/batch_count;accumulated=grads if accumulated is None else tree_map(lambda a,b:a+b,accumulated,grads)
    mx.eval(accumulated);del l,grads,x,y;mx.clear_cache();check('microbatch')
   averaged=tree_map(lambda g:g/batch_count,accumulated);clipped,norm=optim.clip_grad_norm(averaged,1.);mx.eval(clipped,norm);assert bool(mx.isfinite(norm));optimizer.update(model,clipped);mx.eval(model.parameters(),optimizer.state);del accumulated,averaged,clipped;mx.clear_cache();check('update')
   losses.append(dict(step=step+1,loss=step_loss,gradient_norm=float(norm)));save_meta()
   if step<2 or (step+1)%8==0:print('STEP',step+1,'LOSS',round(step_loss,4),'ACTIVE_GIB',round(memory[-1]['peak_active_gib'],3),flush=True)
  model.eval();meta['base_after']=fingerprint(model,False);meta['adapter_after']=fingerprint(model,True);assert meta['base_before']==meta['base_after'];assert meta['adapter_before']!=meta['adapter_after']
  adapter=run/'adapter';adapter.mkdir();atomic_json(adapter/'adapter_config.json',config);live=dict(tree_flatten(model.trainable_parameters()));mx.save_safetensors(str(adapter/'adapters.safetensors'),live);saved=mx.load(str(adapter/'adapters.safetensors'));assert set(saved)==set(live) and all(bool(mx.array_equal(saved[n],v)) for n,v in live.items())
  meta.update(status='completed',updates=updates,examples=len(data) if args.phase=='pilot' else 8,adapter=str(adapter.relative_to(ROOT)),adapter_sha256=file_digest(adapter/'adapters.safetensors'));save_meta();print('COMPLETE',meta['adapter'],flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e));save_meta();raise
if __name__=='__main__':main()
