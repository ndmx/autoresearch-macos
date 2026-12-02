"""Bounded stratified source sampling and exact lexical near-deduplication."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import urllib.request
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from scripts.build_small_language_curriculum import REVISION,BASE,normalized,shingles
SIZE=2227753162
WINDOW=1048576
PATH=ROOT/'data/story-scale-v1'


def complete_records(raw):
    return [r.decode('utf-8').strip() for r in raw.split(b'<|endoftext|>')[1:-1]]


def acceptable(text):
    words=text.split()
    if not 60<=len(words)<=350 or not text.endswith(('.', '!', '?', '"', '”')):return 'length_ending'
    if '<|' in text or 'http://' in text or 'https://' in text:return 'format'
    if any(ord(c)<32 and c not in '\n\t' for c in text):return 'control'
    five=[' '.join(words[i:i+5]).lower() for i in range(len(words)-4)]
    if max(Counter(five).values(),default=0)>=4:return 'repetition'
    return None


def near_unique(sets, protected=0):
    """Exact Jaccard>=.8 rejection via prefix filtering in one global token order."""
    frequency=Counter(x for ss in sets for x in ss)
    index=defaultdict(list);retained=[];duplicates=[]
    for i,ss in enumerate(sets):
        ordered=sorted(ss,key=lambda x:(frequency[x],x))
        prefix=ordered[:len(ss)-math.ceil(.8*len(ss))+1]
        candidates=set(j for x in prefix for j in index[x])
        found=None
        for j in candidates:
            other=sets[j]
            if min(len(ss),len(other)) < .8*max(len(ss),len(other)):continue
            intersection=len(ss & other)
            if 5*intersection>=4*(len(ss)+len(other)-intersection):found=j;break
        if found is not None and i>=protected:duplicates.append((i,found));continue
        retained.append(i)
        for x in prefix:index[x].append(i)
        if i and i%10000==0:print('dedup',i,'retained',len(retained),flush=True)
    return retained,duplicates


def fetch_window(i,path):
    start=((SIZE-WINDOW)*i)//63;end=start+WINDOW-1
    target=path/f'window-{i:02d}.bin';meta_path=path/f'window-{i:02d}.json'
    if target.exists() and meta_path.exists():
        meta=json.loads(meta_path.read_text())
        if meta['start']!=start or meta['sha256']!=file_digest(target):raise ValueError('Saved range changed')
        return meta
    url=BASE+'TinyStoriesV2-GPT4-train.txt?story_scale_window='+str(i)
    req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{end}'})
    with urllib.request.urlopen(req,timeout=45) as response:
        expected=f'bytes {start}-{end}/{SIZE}'
        if response.status!=206 or response.headers.get('Content-Range')!=expected:
            raise ValueError(f'Wrong HTTP range: {response.status} {response.headers.get("Content-Range")} expected {expected}')
        raw=response.read(WINDOW+1)
        if len(raw)!=WINDOW:raise ValueError('Wrong range size')
        meta=dict(start=start,end=end,url=url,status=response.status,content_range=expected,etag=response.headers.get('ETag'))
    target.write_bytes(raw);meta['sha256']=file_digest(target);atomic_json(meta_path,meta)
    print('downloaded window',i,flush=True);return meta


def build(path):
    from prepare import Tokenizer
    import numpy as np
    protected=[]
    for split in ('train','validation'):
        protected += [json.loads(l) for l in (ROOT/'data/small-language-curriculum-v1'/f'{split}.jsonl').open() if json.loads(l)['group']=='stories']
    seen={r['id'] for r in protected};rows=[];reject=Counter()
    for i in range(64):
        for position,text in enumerate(complete_records((path/'raw'/f'window-{i:02d}.bin').read_bytes())):
            reason=acceptable(text)
            if reason:reject[reason]+=1;continue
            key=hashlib.sha256(normalized(text).encode()).hexdigest()
            if key in seen:reject['exact_duplicate_or_protected']+=1;continue
            seen.add(key);rows.append(dict(id=key,text=text,group='stories',source_window=i,record_in_window=position,source_revision=REVISION))
    all_rows=protected+rows
    print('candidate rows',len(rows),'building shingle index',flush=True)
    sets=[shingles(r['text']) for r in all_rows]
    retained,duplicates=near_unique(sets,len(protected))
    rows=[all_rows[i] for i in retained if i>=len(protected)]
    del sets,all_rows
    rows.sort(key=lambda r:hashlib.sha256(('story-scale-v1:'+r['id']).encode()).hexdigest())
    if len(rows)<52000:raise ValueError(f'Only {len(rows)} deduplicated records, need52000; no silent expansion')
    selected={'validation':rows[:2000],'train':rows[2000:52000]}
    tokenizer_path=ROOT/'data/reconstructed-v1/cache/tokenizer'
    tokenizer=Tokenizer.from_directory(str(tokenizer_path));counts={}
    for split,rs in selected.items():
        for r in rs:r['split']=split
        (path/f'{split}.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rs))
        tokens=[];offsets=[0]
        for r in rs:
            ids=tokenizer.encode(r['text'],prepend=tokenizer.get_bos_token_id());tokens.extend(ids);offsets.append(len(tokens))
        np.save(path/f'{split}.stories.tokens.npy',np.asarray(tokens,dtype=np.uint16))
        np.save(path/f'{split}.stories.offsets.npy',np.asarray(offsets,dtype=np.int64))
        counts[split]=dict(documents=len(rs),tokens=len(tokens),windows=dict(Counter(r['source_window'] for r in rs)),max_record_tokens=max(b-a for a,b in zip(offsets,offsets[1:])))
    audit=dict(pre_near_candidates=len(retained)+len(duplicates)-len(protected),after_near_candidates=len(rows),near_duplicates=len(duplicates),rejects=dict(reject),protected_pilot_stories=len(protected),unused=len(rows)-52000)
    atomic_json(path/'dedup-rejections.json',duplicates)
    manifest=dict(name='story-scale-v1',source_revision=REVISION,source_file_bytes=SIZE,download_bytes=64*WINDOW,license_from_card='CDLA-Sharing-1.0',counts=counts,mixture_weights={'stories':1.0},audit=audit,tokenizer_sha256=file_digest(tokenizer_path/'tokenizer.pkl'),builder_sha256=file_digest(Path(__file__)),selection_helper_sha256=file_digest(ROOT/'scripts/build_small_language_curriculum.py'),files_sha256={str(p.relative_to(path)):file_digest(p) for p in path.rglob('*') if p.is_file() and p.name!='manifest.json'})
    atomic_json(path/'manifest.json',manifest);atomic_json(ROOT/'docs/records/story-scale-manifest.json',manifest)
    print(json.dumps(dict(counts=counts,audit=audit)),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--from-saved',action='store_true');args=parser.parse_args()
    if (PATH/'manifest.json').exists():raise ValueError('Completed pack immutable')
    (PATH/'raw').mkdir(parents=True,exist_ok=args.from_saved)
    if not (PATH/'SOURCE_README.md').exists():
        with urllib.request.urlopen(BASE+'README.md',timeout=30) as response:card=response.read(100001)
        if len(card)>100000:raise ValueError('Unexpected source card size')
        (PATH/'SOURCE_README.md').write_bytes(card)
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda i:fetch_window(i,PATH/'raw'),range(64)))
    build(PATH)

if __name__=='__main__':main()
