"""Create or verify the deterministic checked continuation pack."""
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from short_continuations import build,encode,KINDS
from run_support import atomic_json,file_digest

def main():
    from prepare import Tokenizer
    tok=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'));pack=build();out=ROOT/'data/short-continuations-v1';out.mkdir(exist_ok=True)
    for split,rows in pack.items():
        payload=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)
        p=out/(split+'.jsonl')
        if p.exists():assert p.read_text()==payload
        else:p.write_text(payload)
        for r in rows:
            encoded=encode(r,tok);assert ((encoded>>16)!=0).any() and len(encoded)<2048
    manifest=dict(counts={k:len(v) for k,v in pack.items()},sha256={p.name:file_digest(p) for p in out.glob('*.jsonl')},generator_sha256=file_digest(ROOT/'short_continuations.py'),tokenizer_sha256={str(p.relative_to(ROOT)):file_digest(p) for p in (ROOT/'data/reconstructed-v1/cache/tokenizer').iterdir() if p.is_file()},source='Authored templates and symbolic legal trajectories; no external downloads',held_out='Whole unordered character triples; arrangements paired with same withheld cases')
    p=out/'manifest.json'
    if p.exists():
        saved=json.loads(p.read_text());assert {k:v for k,v in saved.items() if k!='generator_sha256'}=={k:v for k,v in manifest.items() if k!='generator_sha256'}
        manifest=saved
    else:atomic_json(p,manifest)
    examples=[next(r for r in pack[s] if r['kind']==k) for s in ('train','arrangements') for k in KINDS]
    atomic_json(ROOT/'docs/records/short-continuations-data.json',dict(**manifest,review_examples=examples))
    print(json.dumps(dict(counts=manifest['counts'],examples=[dict(kind=r['kind'],prompt=r['prompt'],completion=r['completion']) for r in examples]),indent=2))

if __name__=='__main__':main()
