"""Training-context diagnostic only: teacher-forced target loss, not task accuracy."""
import argparse,json,math,os,re,resource,subprocess,sys,time
from pathlib import Path
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
from qwen_stopping_pairs import encode

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--arm',choices=['parent','adapter'],required=True);args=ap.parse_args()
 import mlx.core as mx
 import mlx.nn as nn
 from mlx_lm import load
 rec=ROOT/f'docs/records/qwen-stopping-{args.arm}-training-probe.json';assert not rec.exists()
 train=json.loads((ROOT/'docs/records/qwen-stopping-training-pilot.json').read_text());adapter=ROOT/train['adapter'];assert file_digest(adapter/'adapters.safetensors')==train['adapter_sha256']
 pack=ROOT/'data/qwen3-reasoning-mlx4-v1';manifest=json.loads((pack/'conversion.json').read_text())
 for n,v in manifest['files'].items():assert file_digest(pack/n)==v['sha256']
 def swap():
  m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
 start=time.monotonic();sw=swap();rows=[];memory=[];meta=dict(status='running',diagnostic_only='Teacher-forced loss on training contexts; not independent validation',source_sha256=file_digest(__file__),arm=args.arm,data_sha256=train['data_sha256'],adapter_sha256=train['adapter_sha256'] if args.arm=='adapter' else None,rows=rows,memory=memory)
 def check():
  mx.synchronize();m=dict(active_peak_gib=mx.get_peak_memory()/2**30,live_plus_cache_gib=(mx.get_active_memory()+mx.get_cache_memory())/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-sw)/2**20);memory.append(m)
  assert max(m['active_peak_gib'],m['live_plus_cache_gib'])<=11 and m['rss_gib']<=8 and m['swap_growth_mib']<=128 and time.monotonic()-start<=300
 try:
  mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20);model,tok=load(str(pack),adapter_path=str(adapter) if args.arm=='adapter' else None);model.eval();mx.clear_cache();check()
  datafile=ROOT/'data/qwen-stopping-v1/train.json';assert file_digest(datafile)==train['data_sha256']
  for row in json.loads(datafile.read_text()):
   if row['kind']=='prose':continue
   ids,offset=encode(tok,row);logits=model(mx.array([ids[:-1]]))[:,offset-1:,:].astype(mx.float32);loss=nn.losses.cross_entropy(logits,mx.array([ids[offset:]]),reduction='mean');mx.eval(loss);value=float(loss);assert math.isfinite(value)
   rows.append(dict(id=row['id'],kind=row['kind'],target_tokens=len(ids)-offset,nll=value));del loss,logits;mx.clear_cache();check()
  meta.update(status='completed',mean_nll={k:sum(r['nll'] for r in rows if r['kind']==k)/sum(r['kind']==k for r in rows) for k in ['stop','continue']})
 except BaseException as e:meta.update(status='failed',error=repr(e));raise
 finally:meta['seconds']=time.monotonic()-start;atomic_json(rec,meta)
 print(json.dumps({k:v for k,v in meta.items() if k not in ['rows','memory']},indent=2))
if __name__=='__main__':main()
