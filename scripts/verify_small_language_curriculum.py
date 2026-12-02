"""Reproduce candidate records/tokens and audit hashes without downloads."""
import json
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json
from scripts.build_small_language_curriculum import select_stories,arithmetic,tracking
from prepare import Tokenizer
from document_data import load_pools,weighted_records,packed_batches


def main():
    path=ROOT/'data/small-language-curriculum-v1';meta=json.loads((path/'manifest.json').read_text())
    for n,h in meta['files_sha256'].items():
        if file_digest(path/n)!=h:raise ValueError('Changed file: '+n)
    if file_digest(ROOT/'scripts/build_small_language_curriculum.py')!=meta['builder_sha256']:raise ValueError('Builder changed')
    stories,audit=select_stories((path/'source-prefix.txt').read_bytes())
    if audit!=meta['story_audit']:raise ValueError('Story selection differs')
    expected=stories+arithmetic()+tracking();tokenpath=ROOT/'data/reconstructed-v1/cache/tokenizer'
    if file_digest(tokenpath/'tokenizer.pkl')!=meta['tokenizer_sha256']:raise ValueError('Tokenizer changed')
    tokenizer=Tokenizer.from_directory(str(tokenpath));counts={}
    for split in ('train','validation'):
        rows=[json.loads(l) for l in (path/(split+'.jsonl')).read_text().splitlines()]
        if rows!=[r for r in expected if r['split']==split]:raise ValueError('Rows not reproducible')
        pools,weights=load_pools(path,split)
        for group,records in pools.items():
            texts=[r['text'] for r in rows if r['group']==group]
            if len(records)!=len(texts):raise ValueError('Token record count differs')
            for record,text in zip(records,texts):
                if record.tolist()!=tokenizer.encode(text,prepend=tokenizer.get_bos_token_id()):raise ValueError('Tokens differ')
        stream=weighted_records(pools,weights,42);sample={g:0 for g in pools}
        for _ in range(1000):
            g,t=next(stream);sample[g]+=len(t)
        batches=packed_batches(weighted_records(pools,weights,42),4,512)
        x,y=next(batches)
        if x.shape!=(4,512) or not np.array_equal(x.reshape(-1)[1:],y.reshape(-1)[:-1]):raise ValueError('Packing discontinuity')
        counts[split]=dict(records=len(rows),sampled_1000_document_token_counts=sample)
    arithmetic_rows=arithmetic()
    train_operands={tuple(sorted((r['a'],r['b']))) for r in arithmetic_rows if r['split']=='train'}
    novel_ids=[r['id'] for r in arithmetic_rows if r['split']=='validation' and tuple(sorted((r['a'],r['b']))) not in train_operands]
    fixed=json.loads((ROOT/'docs/records/small-language-arithmetic-evaluation.json').read_text())
    if novel_ids!=fixed['primary_arithmetic_task_ids']:raise ValueError('Arithmetic evaluation subset changed')
    report=dict(verified=True,counts=counts,primary_arithmetic_task_examples=len(novel_ids),checks=['source/output hashes','selection regeneration','problem-group split','all token records','existing loader and packing'],
                trained=False,limitation='Does not certify downloaded story semantics or factuality.')
    atomic_json(ROOT/'docs/records/small-language-curriculum-verification.json',report);print(json.dumps(report,indent=2))

if __name__=='__main__':main()
