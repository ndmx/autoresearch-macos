"""One local 4-bit conversion with an RSS/swap watchdog; original weights untouched."""
import json,os,re,resource,subprocess,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
import mlx.core as mx
from mlx_lm.convert import convert
src=ROOT/'data/qwen3-reasoning-v1';dest=ROOT/'data/qwen3-reasoning-mlx4-v1'
manifest=json.loads((src/'download.json').read_text())
for n,m in manifest['files'].items():assert file_digest(src/n)==m['sha256']
assert not dest.exists()
def swap():
 m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True));return float(m[1])*(2**20 if m[2]=='M' else 2**30)
initial=swap();start=time.monotonic();done=threading.Event();samples=[];record=ROOT/'docs/records/qwen-mlx-conversion.json';assert not record.exists()
meta=dict(status='running',source_manifest=manifest,output=str(dest.relative_to(ROOT)),source_sha256=file_digest(__file__),samples=samples)
def watch():
 while not done.wait(.5):
  m=dict(rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(swap()-initial)/2**20);samples.append(m)
  if m['rss_gib']>8 or m['swap_growth_mib']>128 or time.monotonic()-start>300:
   meta.update(status='resource_stopped',seconds=time.monotonic()-start);atomic_json(record,meta);os._exit(2)
threading.Thread(target=watch,daemon=True).start();atomic_json(record,meta)
try:
 mx.set_default_device(mx.cpu);mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20)
 convert(str(src),str(dest),quantize=True,q_bits=4,q_group_size=64,dtype='float16',trust_remote_code=False)
 done.set();files={str(p.relative_to(dest)):dict(sha256=file_digest(p),bytes=p.stat().st_size) for p in dest.rglob('*') if p.is_file()}
 atomic_json(dest/'conversion.json',dict(source_manifest=manifest,files=files,bits=4,group_size=64,runtime=dict(mlx='0.29.3',mlx_lm='0.28.3')))
 meta.update(status='completed',seconds=time.monotonic()-start,files=files);atomic_json(record,meta);print('CONVERTED',sum(x['bytes'] for x in files.values()),'bytes')
except BaseException as e:
 done.set();meta.update(status='failed',error=repr(e));atomic_json(record,meta);raise
