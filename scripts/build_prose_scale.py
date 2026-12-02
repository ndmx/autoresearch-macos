"""Build 200,000 prose records from pinned, checked 256 MiB source windows."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import urllib.request
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from scripts.build_story_scale import SIZE,complete_records,acceptable
from scripts.build_small_language_curriculum import BASE,REVISION,normalized
from prose_scale import ProtectedIndex
PATH=ROOT/'data/prose-scale-v1';WINDOW=4*1048576;N=64


def fetch(i):
    start=(SIZE-WINDOW)*i//(N-1);end=start+WINDOW-1;p=PATH/'raw'/f'window-{i:02d}.bin';m=p.with_suffix('.json')
    if p.exists() and m.exists():
        v=json.loads(m.read_text());assert v['start']==start and v['end']==end and file_digest(p)==v['sha256'];return
    url=BASE+f'TinyStoriesV2-GPT4-train.txt?prose_scale_window={i}'
    req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{end}'})
    with urllib.request.urlopen(req,timeout=60) as response:
        expected=f'bytes {start}-{end}/{SIZE}';assert response.status==206 and response.headers.get('Content-Range')==expected
        raw=response.read(WINDOW+1);assert len(raw)==WINDOW
        meta=dict(start=start,end=end,url=url,status=response.status,content_range=expected,etag=response.headers.get('ETag'))
    p.write_bytes(raw);atomic_json(m,dict(**meta,sha256=file_digest(p)));print('downloaded',i,flush=True)


def select():
    protected=[json.loads(l)['text'] for l in (ROOT/'data/story-scale-v1/validation.jsonl').open()]
    protected += [r['text'] for r in map(json.loads,(ROOT/'data/small-language-curriculum-v1/validation.jsonl').open()) if r['group']=='stories']
    index=ProtectedIndex(protected);seen={hashlib.sha256(normalized(t).encode()).hexdigest() for t in protected};rows=[];reject=Counter()
    for i in range(N):
        for j,t in enumerate(complete_records((PATH/'raw'/f'window-{i:02d}.bin').read_bytes())):
            reason=acceptable(t)
            if reason:reject[reason]+=1;continue
            key=hashlib.sha256(normalized(t).encode()).hexdigest()
            if key in seen:reject['exact_duplicate_or_validation']+=1;continue
            seen.add(key)
            rows.append(dict(id=key,text=t,group='stories',source_window=i,record_in_window=j,source_revision=REVISION,split='train'))
        print('parsed',i,'candidates',len(rows),flush=True)
    rows.sort(key=lambda r:hashlib.sha256(('prose-scale-v1:'+r['id']).encode()).hexdigest());selected=[]
    for r in rows:
        if index.overlaps(r['text']):reject['validation_near_overlap']+=1;continue
        selected.append(r)
        if len(selected)==200000:break
    assert len(selected)==200000,('Insufficient data; no automatic expansion',len(selected))
    return selected,dict(reject),len(rows),len(protected)


def main():
    p=argparse.ArgumentParser();p.add_argument('--from-saved',action='store_true');p.add_argument('--verify',action='store_true');a=p.parse_args()
    if a.verify:
        m=json.loads((PATH/'manifest.json').read_text())
        for n,h in m['files_sha256'].items():assert file_digest(PATH/n)==h,n
    else:
        assert not (PATH/'manifest.json').exists(),'Completed pack immutable'
        (PATH/'raw').mkdir(parents=True,exist_ok=a.from_saved)
        if not (PATH/'SOURCE_README.md').exists():
            with urllib.request.urlopen(BASE+'README.md',timeout=30) as response:raw=response.read(100001)
            assert len(raw)<=100000;(PATH/'SOURCE_README.md').write_bytes(raw)
        with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(fetch,range(N)))
    rows,reject,candidates,protected=select();payload=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)
    from prepare import Tokenizer
    import numpy as np
    tokpath=ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl';tok=Tokenizer.from_directory(str(tokpath.parent));tokens=[];offsets=[0]
    for r in rows:tokens.extend(tok.encode(r['text'],prepend=tok.get_bos_token_id()));offsets.append(len(tokens))
    arrays={'train.stories.tokens.npy':np.asarray(tokens,dtype=np.uint16),'train.stories.offsets.npy':np.asarray(offsets,dtype=np.int64)}
    if a.verify:
        assert (PATH/'train.jsonl').read_text()==payload
        for n,v in arrays.items():assert np.array_equal(np.load(PATH/n),v)
        atomic_json(ROOT/'docs/records/prose-scale-data-verification.json',dict(verified=True,documents=len(rows),tokens=len(tokens),files=len(m['files_sha256']),manifest_sha256=file_digest(PATH/'manifest.json'),verifier_sha256=file_digest(Path(__file__))))
        print('VERIFIED',len(rows),len(tokens));return
    (PATH/'train.jsonl').write_text(payload)
    for n,v in arrays.items():np.save(PATH/n,v)
    protected_paths=[ROOT/'data/story-scale-v1/validation.jsonl',ROOT/'data/small-language-curriculum-v1/validation.jsonl']
    manifest=dict(name='prose-scale-v1',source_revision=REVISION,source_file_bytes=SIZE,download_bytes=N*WINDOW,license_from_card='CDLA-Sharing-1.0',counts=dict(train=dict(documents=len(rows),tokens=len(tokens),max_record_tokens=max(np.diff(offsets)))),mixture_weights={'stories':1.},tokenizer_sha256=file_digest(tokpath),protected_sha256={str(p):file_digest(p) for p in protected_paths},audit=dict(candidates=candidates,protected_validation=protected,rejects=reject,training_dedup='normalized exact only; near-overlap exclusion applies to protected validation'),builder_sha256=file_digest(Path(__file__)),helper_sha256=file_digest(ROOT/'prose_scale.py'),files_sha256={str(p.relative_to(PATH)):file_digest(p) for p in PATH.rglob('*') if p.is_file() and p.name!='manifest.json'})
    manifest['counts']['train']['max_record_tokens']=int(manifest['counts']['train']['max_record_tokens'])
    atomic_json(PATH/'manifest.json',manifest);atomic_json(ROOT/'docs/records/prose-scale-data.json',manifest)
    # Predeclared, hash-ordered training editorial sample; never selects validation outputs.
    atomic_json(ROOT/'docs/records/prose-scale-editorial-sample.json',rows[:16]);print('BUILT',len(rows),len(tokens),flush=True)

if __name__=='__main__':main()
