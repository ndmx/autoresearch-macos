"""Bounded pretrained360M LoRA SFT with fixed 2400-update endpoint."""
import argparse,gc,hashlib,importlib.metadata,json,math,random,re,resource,shutil,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['smoke','pilot'],required=True);args=ap.parse_args()
 import torch
 from transformers import AutoTokenizer,AutoModelForCausalLM
 from peft import LoraConfig,get_peft_model,get_peft_model_state_dict,set_peft_model_state_dict
 from safetensors.torch import load_file
 torch.set_num_threads(4);torch.manual_seed(42);random.seed(42)
 output=ROOT/f'docs/records/small-prose-coverage-{args.phase}.json';assert not output.exists()
 datafile=ROOT/'docs/records/small-prose-coverage-data.json';data=json.loads(datafile.read_text());pack=ROOT/'data/smollm2-360m-instruct-v1';manifest=json.loads((pack/'download.json').read_text())
 for name,v in manifest['files'].items():assert file_digest(pack/name)==v['sha256']
 for name,digest in data['source_hashes'].items():assert file_digest(ROOT/name)==digest
 if args.phase=='pilot':
  smoke=json.loads((ROOT/'docs/records/small-prose-coverage-smoke.json').read_text());assert smoke['status']=='completed' and smoke['data_sha256']==file_digest(datafile)
 run=ROOT/'runs'/('small-prose-coverage-'+args.phase+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src,name in [(Path(__file__),'source.py'),(datafile,'data.json'),(ROOT/'docs/SMALL_PROSE_COVERAGE.md','protocol.md'),(ROOT/'scripts/build_small_prose_coverage.py','build_data.py')]:shutil.copy2(src,run/name)
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(1024**2 if m[2]=='M' else 1024**3)
 started=time.monotonic();sw=swap();memory=[]
 meta=dict(base_precision='float32',padding_length=256,padding_mode='causal-right-padding-loss-mask-only',status='running',run=run.name,phase=args.phase,seed=42,revision=manifest['revision'],data_sha256=file_digest(datafile),source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),environment={k:importlib.metadata.version(k) for k in ['torch','transformers','peft','accelerate']},swap_before=sw,memory=memory,checkpoints={},exposure={k:dict(examples=0,input_tokens=0,target_tokens=0,padded_tokens=0) for k in data['groups']})
 def sample(phase):
  torch.mps.synchronize();v=dict(phase=phase,driver=torch.mps.driver_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(v)
  assert v['driver']<=4*1024**3 and v['rss']<=6*1024**3 and v['swap']-sw<=128*1024**2,'Memory cap exceeded'
  assert time.monotonic()-started<(300 if args.phase=='smoke' else 3900),'Time cap exceeded'
 def fingerprint(model,trainable):
  h=hashlib.sha256()
  for n,p in model.named_parameters():
   if p.requires_grad==trainable:h.update(n.encode());h.update(p.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
 try:
  tok=AutoTokenizer.from_pretrained(pack,local_files_only=True);base=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,torch_dtype=torch.float32,device_map={'':'mps'},attn_implementation='sdpa')
  model=get_peft_model(base,LoraConfig(r=16,lora_alpha=32,lora_dropout=.05,target_modules=['q_proj','v_proj'],bias='none',task_type='CAUSAL_LM'));trainable=[p for p in model.parameters() if p.requires_grad]
  previous=json.loads((ROOT/'docs/records/small-prose-repair-pilot.json').read_text());chosen=previous['checkpoints'][previous['selected_step']];adapter=ROOT/'runs'/previous['run']/chosen['path']/'adapter_model.safetensors';assert file_digest(adapter)==chosen['sha256'];state=load_file(adapter);set_peft_model_state_dict(model,state);live=get_peft_model_state_dict(model);assert set(state)==set(live) and all(torch.equal(state[n],live[n].detach().cpu()) for n in state);del state,live;meta.update(starting_run=previous['run'],starting_adapter_sha256=chosen['sha256'],optimizer_restarted=True)
  assert all('lora_' in n for n,p in model.named_parameters() if p.requires_grad);assert all(p.dtype==torch.float32 for p in trainable)
  meta.update(trainable_parameters=sum(p.numel() for p in trainable),frozen_parameters=sum(p.numel() for p in model.parameters() if not p.requires_grad),base_before=fingerprint(model,False),adapter_before=fingerprint(model,True));sample('loaded')
  def encode(r):
   prefix=tok.apply_chat_template([dict(role='system',content=r['system']),dict(role='user',content=r['prompt'])],tokenize=True,add_generation_prompt=True);answer=tok.encode(r['answer'],add_special_tokens=False)+[tok.eos_token_id];assert len(prefix)+len(answer)<=512
   ids=prefix+answer;labels=[-100]*len(prefix)+answer;assert len(ids)<=256
   mask=[1]*len(ids)+[0]*(256-len(ids));return ids+[tok.eos_token_id]*(256-len(ids)),labels+[-100]*(256-len(ids)),len(answer),mask
  groups={k:[encode(r) for r in v] for k,v in data['groups'].items()};dev=[(r['kind'],encode(r)) for r in data['development']]
  def development():
   model.eval();sums={k:[0.,0] for k in groups}
   with torch.inference_mode():
    for kind,(ids,labels,n,mask) in dev:
     x=torch.tensor([ids],device='mps');y=torch.tensor([labels],device='mps');out=model(input_ids=x,labels=y,use_cache=False);value=out.loss.item();assert math.isfinite(value);sums[kind][0]+=value*n;sums[kind][1]+=n;del x,y,out
   result={k:s/n for k,(s,n) in sums.items()};result['selection']=.4*result['story']+.4*result['tracking']+.2*result['instruction'];sample('development');return result
  if args.phase=='pilot':meta['parent_development']=development();print('PARENT DEV',meta['parent_development'],flush=True)
  model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False});model.config.use_cache=False;model.train()
  opt=torch.optim.AdamW(trainable,lr=5e-5,weight_decay=0,foreach=False);rng=random.Random(42);orders={k:[] for k in groups};block=[];losses=[];stream=hashlib.sha256();steps=6 if args.phase=='smoke' else 2400;seen={k:set() for k in groups};template_counts={}
  for step in range(steps):
   lr=5e-5*(min(1.,(step+1)/100) if step<100 else .1+.9*.5*(1+math.cos(math.pi*(step-100)/2300)))
   for g in opt.param_groups:g['lr']=lr
   opt.zero_grad(set_to_none=True);value=0
   for micro in range(2):
    if args.phase=='smoke':kind=list(groups)[step%3];idx=max(range(len(groups[kind])),key=lambda i:sum(groups[kind][i][3]))
    else:
     if not block:block=['story']*4+['tracking']*4+['instruction']*2;rng.shuffle(block)
     kind=block.pop()
     if not orders[kind]:orders[kind]=list(range(len(groups[kind])));rng.shuffle(orders[kind])
     idx=orders[kind].pop()
    seen[kind].add(idx);template=data['groups'][kind][idx].get('template','other');template_counts[template]=template_counts.get(template,0)+1
    ids,labels,n,mask=groups[kind][idx];stream.update(f'{kind}:{idx}\n'.encode());ex=meta['exposure'][kind];ex['examples']+=1;ex['input_tokens']+=sum(mask);ex['padded_tokens']+=len(ids);ex['target_tokens']+=n
    x=torch.tensor([ids],device='mps');y=torch.tensor([labels],device='mps');out=model(input_ids=x,labels=y,use_cache=False);loss=out.loss;assert torch.isfinite(loss).item();value+=loss.item()/2;(loss/2).backward();del x,y,out,loss;sample('backward')
   norm=torch.nn.utils.clip_grad_norm_(trainable,1.,error_if_nonfinite=True);opt.step();sample('step');losses.append(dict(step=step+1,loss=value,lr=lr,grad_norm=float(norm)))
   if step<2 or (step+1)%50==0:print('STEP',step+1,'LOSS',round(value,4),'DRIVER',round(memory[-1]['driver']/2**30,3),flush=True);atomic_json(run/'losses.json',losses)
   if args.phase=='pilot' and step+1 in [600,1200,1800,2400]:
    opt.zero_grad(set_to_none=True);model.gradient_checkpointing_disable();devscore=development();dest=run/f'adapter-{step+1}';model.save_pretrained(dest,safe_serialization=True)
    saved=load_file(dest/'adapter_model.safetensors');live=get_peft_model_state_dict(model);assert set(saved)==set(live) and all(torch.equal(saved[n],live[n].detach().cpu()) for n in saved);del saved,live
    torch.save(dict(optimizer=opt.state_dict(),cpu_rng=torch.get_rng_state(),mps_rng=torch.mps.get_rng_state(),sampler_rng=rng.getstate(),orders=orders,block=block,step=step+1),dest/'training_state.pt')
    meta['checkpoints'][str(step+1)]=dict(development=devscore,path=dest.name,sha256=file_digest(dest/'adapter_model.safetensors'));atomic_json(run/'run.json',meta);print('CHECKPOINT',step+1,devscore,flush=True)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False});model.train()
  opt.zero_grad(set_to_none=True);meta['base_after']=fingerprint(model,False);meta['adapter_after']=fingerprint(model,True);assert meta['base_before']==meta['base_after'] and meta['adapter_before']!=meta['adapter_after']
  if args.phase=='pilot':
   meta['selected_step']='2400';meta['unique_examples']={k:len(v) for k,v in seen.items()};meta['template_presentations']=template_counts;assert all(len(seen[k])==len(groups[k]) for k in groups)
   torch.save(dict(optimizer=opt.state_dict(),cpu_rng=torch.get_rng_state(),mps_rng=torch.mps.get_rng_state(),sampler_rng=rng.getstate(),orders=orders,block=block,step=steps),run/'training_state.pt')
  meta.update(status='completed',steps=steps,losses=losses,stream_sha256=stream.hexdigest(),seconds=time.monotonic()-started,swap_after=swap());atomic_json(run/'run.json',meta);atomic_json(output,meta);print('COMPLETED',meta.get('selected_step'),flush=True)
 except BaseException as e:
  meta.update(status='failed',error=repr(e),seconds=time.monotonic()-started);atomic_json(run/'run.json',meta);atomic_json(output,meta);raise
if __name__=='__main__':main()
