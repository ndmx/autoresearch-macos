"""Weight-changing feasibility smoke for a fresh 19.67M Llama-style prose model."""
import hashlib,json,resource,shutil,subprocess,sys,time,re
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def main():
 import torch
 import torch.nn.functional as F
 from transformers import LlamaConfig,LlamaForCausalLM
 from document_data import load_pools,weighted_records,packed_batches
 output=ROOT/'docs/records/smollm2-style-smoke.json';assert not output.exists()
 torch.set_num_threads(4);torch.manual_seed(42)
 config=ROOT/'experiments/smollm2-style-20m.json';run=ROOT/'runs'/('smollm2-style-smoke-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'));run.mkdir()
 for src,name in [(Path(__file__),'source.py'),(config,'config.json'),(ROOT/'docs/SMOLLM2_STYLE_SMALL.md','protocol.md'),(ROOT/'document_data.py','document_data.py')]:shutil.copy2(src,run/name)
 inputs={}
 for corpus in ['prose-scale-v1','story-scale-v1']:
  pack=ROOT/'data'/corpus;m=json.loads((pack/'manifest.json').read_text());inputs[str(pack/'manifest.json')]=file_digest(pack/'manifest.json')
  for name,digest in m['files_sha256'].items():assert file_digest(pack/name)==digest;inputs[str(pack/name)]=digest
 token=ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl';assert file_digest(token)==m['tokenizer_sha256'];inputs[str(token)]=file_digest(token)
 def stream(corpus,split,seed):
  pools,_=load_pools(ROOT/'data'/corpus,split);return packed_batches(weighted_records({'stories':pools['stories']},{'stories':1},seed),4,256)
 train=stream('prose-scale-v1','train',42);val=stream('story-scale-v1','validation',0);validation=[next(val) for _ in range(4)]
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(1024**2 if m[2]=='M' else 1024**3)
 started=time.monotonic();sw=swap();memory=[]
 meta=dict(status='running',run=run.name,seed=42,inputs_sha256=inputs,source_sha256=file_digest(run/'source.py'),config_sha256=file_digest(config),memory=memory,swap_before=sw)
 atomic_json(run/'run.json',meta)
 def sample():
  torch.mps.synchronize();v=dict(driver=torch.mps.driver_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(v)
  assert v['driver']<4*1024**3 and v['rss']<6*1024**3 and v['swap']-sw<=512*1024**2 and time.monotonic()-started<300
 def digest(model):
  h=hashlib.sha256()
  for n,p in model.named_parameters():h.update(n.encode());h.update(p.detach().cpu().numpy().tobytes())
  return h.hexdigest()
 try:
  model=LlamaForCausalLM(LlamaConfig(**json.loads(config.read_text()))).to('mps');model.config.use_cache=False
  meta['parameters']=sum(p.numel() for p in model.parameters());assert meta['parameters']==19666560
  assert model.lm_head.weight is model.model.embed_tokens.weight
  meta['initial_hash']=digest(model);sample()
  def loss(x,y):
   # packed_batches already shifts targets; avoid Transformers' second shift.
   logits=model(torch.tensor(x,device='mps'),use_cache=False).logits
   return F.cross_entropy(logits.reshape(-1,8192),torch.tensor(y,device='mps').reshape(-1))
  def evaluate():
   model.eval()
   with torch.inference_mode():v=sum(loss(x,y).item() for x,y in validation)/len(validation)
   sample();return v
  meta['validation_before']=evaluate();model.train();opt=torch.optim.AdamW(model.parameters(),lr=3e-4,weight_decay=.01,foreach=False);losses=[];h=hashlib.sha256()
  for step in range(16):
   x,y=next(train);h.update(x.tobytes());h.update(y.tobytes());opt.zero_grad(set_to_none=True);value=loss(x,y);assert torch.isfinite(value);value.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True);opt.step();losses.append(value.item());sample()
  meta['validation_after']=evaluate();meta['final_hash']=digest(model);assert meta['initial_hash']!=meta['final_hash']
  model.save_pretrained(run/'model',safe_serialization=True)
  loaded=LlamaForCausalLM.from_pretrained(run/'model',local_files_only=True);assert digest(loaded)==meta['final_hash']
  meta.update(status='completed',steps=16,tokens=16384,precision='float32',losses=losses,stream_sha256=h.hexdigest(),serialized_sha256=file_digest(run/'model/model.safetensors'),reload_verified=True,seconds=time.monotonic()-started,swap_after=swap())
  atomic_json(run/'run.json',meta);atomic_json(output,meta);print(json.dumps({k:meta[k] for k in ['status','parameters','tokens','validation_before','validation_after','seconds']},indent=2))
 except BaseException as e:
  meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta);atomic_json(output,meta);raise
if __name__=='__main__':main()
