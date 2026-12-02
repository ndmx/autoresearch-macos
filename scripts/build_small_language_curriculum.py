"""Bounded, provenance-preserving candidate corpus; no model training."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

REVISION='f54c09fd23315a6f9c86f9dc80f725de7d8f9c64'
BASE=f'https://huggingface.co/datasets/roneneldan/TinyStories/resolve/{REVISION}/'
MAX_BYTES=4*1024*1024


def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def normalized(text):return ' '.join(re.findall(r"[a-z0-9']+",text.lower()))
def shingles(text):
    words=normalized(text).split()
    return {' '.join(words[i:i+5]) for i in range(max(1,len(words)-4))}


def download(path):
    path.mkdir(parents=True,exist_ok=False)
    with urllib.request.urlopen(BASE+'README.md',timeout=30) as response:
        card=response.read(100_001)
    if len(card)>100_000:raise ValueError('Unexpected source card size')
    (path/'SOURCE_README.md').write_bytes(card)
    req=urllib.request.Request(BASE+'TinyStoriesV2-GPT4-train.txt',headers={'Range':f'bytes=0-{MAX_BYTES-1}'})
    with urllib.request.urlopen(req,timeout=30) as response:
        # Even servers ignoring Range cannot cause an unbounded body download.
        raw=response.read(MAX_BYTES)
        headers=dict(status=response.status,content_range=response.headers.get('Content-Range'),etag=response.headers.get('ETag'))
    (path/'source-prefix.txt').write_bytes(raw)
    atomic_json(path/'source.json',dict(repository='roneneldan/TinyStories',revision=REVISION,
        source_split='train',file='TinyStoriesV2-GPT4-train.txt',url=BASE+'TinyStoriesV2-GPT4-train.txt',
        license_from_card='CDLA-Sharing-1.0',downloaded_bytes=len(raw),max_bytes=MAX_BYTES,
        source_sha256=file_digest(path/'source-prefix.txt'),headers=headers,
        limitation='Convenience prefix, not a random sample; incomplete trailing document excluded.'))


def select_stories(raw):
    # Only complete records. Split bytes before decoding to handle a partial UTF-8 tail.
    records=raw.split(b'<|endoftext|>')[:-1]
    accepted=[];reject=Counter();seen=set();index=defaultdict(set);sets=[]
    for source_index,record in enumerate(records):
        text=record.decode('utf-8').strip();words=text.split();key=normalized(text)
        if not 60<=len(words)<=350 or not text.endswith(('.', '!', '?', '"', '”')):
            reject['length_or_incomplete_ending']+=1;continue
        if '<|' in text or 'http://' in text or 'https://' in text:
            reject['format']+=1;continue
        if key in seen:reject['exact_duplicate']+=1;continue
        ss=shingles(text);candidates=set().union(*(index[s] for s in ss))
        if any(len(ss & sets[i])/len(ss | sets[i])>=.8 for i in candidates):
            reject['near_duplicate']+=1;continue
        row=dict(id=digest(key),group='stories',text=text,source_index=source_index,
                 source_revision=REVISION,validation='length/format/dedup only; not fact checked')
        row['split']='validation' if int(row['id'][:8],16)%10==0 else 'train'
        accepted.append(row);seen.add(key);sets.append(ss)
        for s in ss:index[s].add(len(sets)-1)
        if len(accepted)==1200:break
    return accepted,dict(complete_source_records=len(records),accepted=len(accepted),rejected=dict(reject),near_duplicate_jaccard=.8)


def arithmetic():
    rows=[]
    # Every surface variant of an operand pair stays in the same split.
    for a in range(1,31):
        for b in range(1,21):
            group=digest(f'arithmetic:{a}:{b}');split='validation' if int(group[:8],16)%10==0 else 'train'
            for op in ('add','subtract'):
                value=a+b if op=='add' else a-b
                # Independent inverse checks, rather than trusting generated prose.
                assert (value-b==a) if op=='add' else (value+b==a)
                symbol='+' if op=='add' else '-'
                prompt=f'Calculate {a} {symbol} {b}.'
                rows.append(dict(id=digest(prompt),group='arithmetic',split=split,problem_group=group,
                    text=f'Question: {prompt}\nAnswer: {value}',a=a,b=b,operation=op,answer=value,
                    validation='integer computation plus inverse check'))
    return rows


def tracking():
    import curated_tracking as ct
    rows=[]
    # Keep original train/dev boundaries and paired-story groups.
    for split,stories in ct.build().items():
        for r in stories:
            rows.append(dict(id=r['id'],group='tracking',split='train' if split=='train' else 'validation',
                problem_group=r['pair_id'],text=r['story']+'\nQuestion: Where is the '+r['names'][2]+'?\nAnswer: '+r['answer'],
                answer=r['answer'],validation='legal simulator replay',category=r['category']))
    return rows


def build(path):
    from prepare import Tokenizer
    import numpy as np
    raw=(path/'source-prefix.txt').read_bytes()
    source=json.loads((path/'source.json').read_text())
    if file_digest(path/'source-prefix.txt')!=source['source_sha256']:raise ValueError('Source changed')
    stories,audit=select_stories(raw)
    rows=stories+arithmetic()+tracking()
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate rows')
    if {normalized(r['text']) for r in rows if r['split']=='train'} & {normalized(r['text']) for r in rows if r['split']=='validation'}:raise ValueError('Text leakage')
    groups={s:{r.get('problem_group',r['id']) for r in rows if r['split']==s} for s in ('train','validation')}
    if groups['train'] & groups['validation']:raise ValueError('Problem-group leakage')
    tokenizer_path=ROOT/'data/reconstructed-v1/cache/tokenizer'
    tokenizer=Tokenizer.from_directory(str(tokenizer_path));counts={};byte_counts={}
    for split in ('train','validation'):
        selected=[r for r in rows if r['split']==split]
        (path/(split+'.jsonl')).write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in selected))
        counts[split]={};byte_counts[split]={}
        for group in ('stories','arithmetic','tracking'):
            records=[r['text'] for r in selected if r['group']==group];tokens=[];offsets=[0]
            for text in records:
                ids=tokenizer.encode(text,prepend=tokenizer.get_bos_token_id());tokens.extend(ids);offsets.append(len(tokens))
            np.save(path/f'{split}.{group}.tokens.npy',np.array(tokens,dtype=np.uint16))
            np.save(path/f'{split}.{group}.offsets.npy',np.array(offsets,dtype=np.int64))
            counts[split][group]=dict(documents=len(records),tokens=len(tokens),max_record_tokens=max(b-a for a,b in zip(offsets,offsets[1:])))
            byte_counts[split][group]=sum(len(t.encode()) for t in records)
    manifest=dict(name='small-language-curriculum-v1',stage='candidate_not_trained',source=source,story_audit=audit,
        counts=counts,text_bytes=byte_counts,tokenizer_sha256=file_digest(tokenizer_path/'tokenizer.pkl'),
        builder_sha256=file_digest(Path(__file__)),mixture_weights=dict(stories=.6,arithmetic=.2,tracking=.2),
        mixture_note='Proposed sampling by tokens; raw stored proportions differ. No training performed.',
        evaluation='Same held-out streams for old-data and new-data models; task accuracy separately from language loss. Original specialist final test excluded.',
        limitations=['Prefix sample is not representative.','Story fluency/factuality not manually certified.','No code or general-assistant instructions yet.','Synthetic exercises are narrow.'],
        files_sha256={p.name:file_digest(p) for p in path.iterdir() if p.is_file() and p.name!='manifest.json'})
    atomic_json(path/'manifest.json',manifest)
    atomic_json(ROOT/'docs/records/small-language-curriculum-manifest.json',manifest)
    print(json.dumps(dict(story_audit=audit,counts=counts),indent=2))


def main():
    p=argparse.ArgumentParser();p.add_argument('--from-saved',action='store_true');a=p.parse_args()
    path=ROOT/'data/small-language-curriculum-v1'
    if not a.from_saved:download(path)
    if (path/'manifest.json').exists():raise ValueError('Completed candidate is immutable; use a new version')
    build(path)

if __name__=='__main__':main()
