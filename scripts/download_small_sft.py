"""Pin and verify the selected small pretrained model; never overwrite weights."""
import hashlib,json,requests
from pathlib import Path
p=Path('data/smollm2-360m-instruct-v1');p.mkdir(parents=True,exist_ok=True);repo='HuggingFaceTB/SmolLM2-360M-Instruct'
meta_path=p/'hub-metadata.json'
if meta_path.exists():meta=json.loads(meta_path.read_text())
else:
 r=requests.get(f'https://huggingface.co/api/models/{repo}?blobs=true',timeout=30);r.raise_for_status();meta=r.json();meta_path.write_text(json.dumps(meta,indent=2)+'\n')
rev=meta['sha'];files={}
for name in ['config.json','generation_config.json','README.md','tokenizer.json','tokenizer_config.json','special_tokens_map.json','merges.txt','vocab.json','model.safetensors']:
 row=next(s for s in meta['siblings'] if s['rfilename']==name);f=p/name
 if not f.exists():
  r=requests.get(f'https://huggingface.co/{repo}/resolve/{rev}/{name}',stream=True,timeout=(30,90));r.raise_for_status();part=f.with_suffix(f.suffix+'.part')
  with part.open('wb') as out:
   for chunk in r.iter_content(4*1024*1024):out.write(chunk)
  assert part.stat().st_size==row['size'];part.replace(f)
 digest=hashlib.sha256(f.read_bytes()).hexdigest();assert f.stat().st_size==row['size']
 if row.get('lfs'):assert digest==row['lfs']['sha256']
 files[name]=dict(sha256=digest,bytes=f.stat().st_size);print('VERIFIED',name,f.stat().st_size,flush=True)
(p/'download.json').write_text(json.dumps(dict(repo=repo,revision=rev,files=files),indent=2)+'\n');print('PINNED',rev,flush=True)
