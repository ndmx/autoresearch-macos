"""Download a pinned Qwen reasoning checkpoint, verifying upstream LFS hashes."""
import hashlib,json,urllib.request
from pathlib import Path
REPO='Qwen/Qwen3-1.7B'
REV='70d244cc86ccca08cf5af4e1e306ecf908b1ad5e'
p=Path('data/qwen3-reasoning-v1');p.mkdir(parents=True,exist_ok=True)
with urllib.request.urlopen(f'https://huggingface.co/api/models/{REPO}/revision/{REV}?blobs=true',timeout=60) as r:meta=json.load(r)
assert meta['sha']==REV
(p/'hub-metadata.json').write_text(json.dumps(meta,indent=2))
files={}
for row in meta['siblings']:
 n=row['rfilename']
 if not (n.endswith(('.json','.safetensors')) or n in ['README.md','LICENSE','merges.txt','vocab.json']):continue
 f=p/n
 if not f.exists():
  part=f.with_suffix(f.suffix+'.part')
  with urllib.request.urlopen(f'https://huggingface.co/{REPO}/resolve/{REV}/{n}',timeout=120) as r,part.open('wb') as o:
   while chunk:=r.read(8*1024*1024):o.write(chunk)
  assert part.stat().st_size==row['size'];part.replace(f)
 h=hashlib.sha256()
 with f.open('rb') as r:
  while chunk:=r.read(8*1024*1024):h.update(chunk)
 assert f.stat().st_size==row['size']
 if row.get('lfs'):assert h.hexdigest()==row['lfs']['sha256']
 files[n]={'bytes':f.stat().st_size,'sha256':h.hexdigest()};print('Verified',n,flush=True)
(p/'download.json').write_text(json.dumps(dict(repo=REPO,revision=REV,files=files),indent=2)+'\n')
