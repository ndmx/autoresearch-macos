"""Build intact JSONL records and frozen-tokenizer pools without overwriting v1."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import shutil
import sys

import numpy as np
from huggingface_hub import hf_hub_download
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.rebuild_corpus import rows,render
from scripts.audit_kjv import read_verses
from run_support import atomic_json,file_digest

WEIGHTS={'code':.30,'math':.30,'conversation':.25,'bible':.15}

def bible_split(book,chapter,validation_keys):
    return 'validation' if (book,chapter) in validation_keys else 'train'

def structured_text(row,source):
    fields=source['fields']
    if fields==['messages']:
        return '\n\n'.join(f"{m['role'].capitalize()}: {m['content']}" for m in row['messages']).strip()
    if fields in (['question','answer'],['problem','solution']):
        return f"User: {row[fields[0]].strip()}\n\nAssistant: {row[fields[1]].strip()}"
    return render(row,fields)

def build(output):
    if output.exists():raise FileExistsError('Choose a new output; existing corpora are immutable')
    old=ROOT/'data/reconstructed-v1';manifest=json.loads((old/'manifest.json').read_text())
    memberships={s:set(json.loads((old/f'{s}.document-hashes.json').read_text())) for s in ('train','validation')}
    records={'train':[],'validation':[]};seen=set();source_info=[]
    for src in manifest['sources']:
        path=hf_hub_download(repo_id=src['repo'],filename=src['file'],revision=src['revision'],repo_type='dataset',local_files_only=True)
        assert file_digest(path)==src['source_file_sha256']
        category='conversation' if src['repo']=='HuggingFaceTB/smoltalk' else 'code' if src['repo'] in ('nampdn-ai/tiny-codes','bigcode/the-stack-smol') else 'math'
        selected=0
        for row in rows(path):
            original=render(row,src['fields'])
            if not original:continue
            selected+=1;key=hashlib.sha256(original.encode()).hexdigest()
            if key not in seen:
                seen.add(key);split='train' if key in memberships['train'] else 'validation'
                assert key in memberships[split]
                text=structured_text(row,src)
                records[split].append({'id':key,'group':category,'source':src['repo'],'text':text})
            if selected==src['max_rows']:break
        source_info.append(src)
    assert seen==memberships['train']|memberships['validation']
    bibles={version:read_verses(ROOT/'EN-English'/f'{version}.csv') for version in ('kjv','asv')}
    chapters={}
    for version,verses in bibles.items():
        grouped=defaultdict(list)
        for verse in verses:grouped[(verse['book_number'],verse['chapter'])].append(verse)
        chapters[version]=grouped
    keys=set(chapters['kjv'])
    assert keys==set(chapters['asv'])
    ranked=sorted(keys,key=lambda k:hashlib.sha256(f'mixed-v2-bible:{k[0]}:{k[1]}'.encode()).hexdigest())
    validation_keys=set(ranked[:max(1,int(len(keys)*.05))])
    for version,groups in chapters.items():
        for (book,chapter),verses in groups.items():
            text=f"{version.upper()} — {verses[0]['book']} {chapter}\n\n"+' '.join(v['text'].replace('¶','').strip() for v in verses)
            split=bible_split(book,chapter,validation_keys)
            records[split].append({'id':f'bible:{version}:{book}:{chapter}','parallel_group':f'bible:{book}:{chapter}',
                'group':'bible','source':version,'text':text})
    for split in records:
        records[split].sort(key=lambda d:hashlib.sha256(('mixed-v2:'+d['id']).encode()).hexdigest())
    assert not ({hashlib.sha256(r['text'].encode()).hexdigest() for r in records['train']} & {hashlib.sha256(r['text'].encode()).hexdigest() for r in records['validation']})
    from prepare import Tokenizer
    tokenizer=Tokenizer.from_directory(str(old/'cache/tokenizer'));bos=tokenizer.get_bos_token_id()
    output.mkdir(parents=True);outputs={};assets={};counts={}
    for split,docs in records.items():
        path=output/f'{split}.jsonl'
        with path.open('w') as f:
            for d in docs:f.write(json.dumps(d,ensure_ascii=False)+'\n')
        outputs[split]={'file':path.name,'documents':len(docs),'sha256':file_digest(path)}
        atomic_json(output/f'{split}.document-hashes.json',[d['id'] for d in docs])
        assets[f'{split}.document-hashes.json']=file_digest(output/f'{split}.document-hashes.json')
        counts[split]={}
        for group in WEIGHTS:
            subset=[d for d in docs if d['group']==group];arrays=[];offsets=[0]
            for start in range(0,len(subset),128):
                for tokens in tokenizer.encode([d['text'] for d in subset[start:start+128]],prepend=bos):
                    arrays.append(np.asarray(tokens,dtype=np.int32));offsets.append(offsets[-1]+len(tokens))
            np.save(output/f'{split}.{group}.tokens.npy',np.concatenate(arrays))
            np.save(output/f'{split}.{group}.offsets.npy',np.asarray(offsets,dtype=np.int64))
            for suffix in ('tokens','offsets'):
                name=f'{split}.{group}.{suffix}.npy';assets[name]=file_digest(output/name)
            counts[split][group]={'documents':len(subset),'tokens_including_bos':offsets[-1]}
            print(split,group,counts[split][group],flush=True)
    frozen={p.name:file_digest(p) for p in (old/'cache/tokenizer').iterdir() if p.is_file()}
    shutil.copytree(old/'cache/tokenizer',output/'cache/tokenizer')
    new={'name':'mixed-v2','format':'intact-jsonl-v2','mixture_weights':WEIGHTS,'outputs':outputs,'assets_sha256':assets,'inventory':counts,
        'sources':source_info,'parent_manifest_sha256':file_digest(old/'manifest.json'),'frozen_tokenizer_sha256':frozen,
        'bible_sources':{v:{'path':str(ROOT/'EN-English'/f'{v}.csv'),'sha256':file_digest(ROOT/'EN-English'/f'{v}.csv')} for v in bibles},
        'bible_validation_groups':[f'bible:{b}:{c}' for b,c in sorted(validation_keys)],
        'policy':'Old source split membership preserved. Parallel Bible chapters grouped across translations. Whole records interleaved by target token weights; long records continue without discarded tails. Groups cycle independently; repeat exposure is deliberate.',
        'limitations':['No semantic deduplication across sources or across different Bible passages.','Causal attention can cross document-start boundaries. Records longer than context span windows; earlier context is unavailable across windows.','Group ratios are approximate over finite prefixes; a large record can temporarily dominate.','Epoch field is fixed at 1 because groups cycle independently; num_steps and token counts are authoritative.']}
    atomic_json(output/'manifest.json',new)
    atomic_json(output/'cache/tokenizer-provenance.json',{'manifest_sha256':file_digest(output/'manifest.json'),'prepare_source_sha256':file_digest(ROOT/'prepare.py'),'document_data_sha256':file_digest(ROOT/'document_data.py')})
    print('Built',output)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'data/mixed-v2');build(p.parse_args().output)
