import requests,json,hashlib,time
from pathlib import Path
p=Path('data/smollm2-reference-v1');repo='HuggingFaceTB/SmolLM2-1.7B-Instruct';rev='31b70e2e869a7173562077fd711b654946d38674'
r=requests.get(f'https://huggingface.co/api/models/{repo}/revision/{rev}?blobs=true',timeout=30);r.raise_for_status();meta=r.json();(p/'hub-metadata.json').write_text(json.dumps(meta,indent=2));files={}
for name in ['config.json','generation_config.json','README.md','tokenizer.json','tokenizer_config.json','special_tokens_map.json','merges.txt','vocab.json','eval_results.json','model.safetensors']:
 row=next(s for s in meta['siblings'] if s['rfilename']==name);f=p/name
 if not f.exists():
  response=requests.get(f'https://huggingface.co/{repo}/resolve/{rev}/{name}',stream=True,timeout=(30,90));response.raise_for_status();part=f.with_suffix(f.suffix+'.part')
  with part.open('wb') as out:
   for chunk in response.iter_content(8*1024*1024):out.write(chunk)
  assert part.stat().st_size==row['size'];part.replace(f)
 h=hashlib.sha256()
 with f.open('rb') as source:
  for chunk in iter(lambda:source.read(8*1024*1024),b''):h.update(chunk)
 digest=h.hexdigest();assert f.stat().st_size==row['size']
 if row.get('lfs'):assert digest==row['lfs']['sha256']
 files[name]=dict(sha256=digest,bytes=f.stat().st_size);print('VERIFIED',name,f.stat().st_size,flush=True)
(p/'download.json').write_text(json.dumps(dict(repo=repo,revision=rev,files=files),indent=2));print('COMPLETED',sum(x['bytes'] for x in files.values()),flush=True)
