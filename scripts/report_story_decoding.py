"""Independently score saved decoding outputs and apply predeclared gates."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import statistics
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    ap=argparse.ArgumentParser();ap.add_argument('run');a=ap.parse_args();run=Path(a.run).resolve()
    meta=json.loads((run/'run.json').read_text());assert meta['status']=='completed'
    for mapping,base in ((meta['inputs_sha256'],Path('/')),(meta['source_sha256'],run),(meta['outputs_sha256'],run)):
        for name,h in mapping.items():assert file_digest(base/name)==h
    cfg=json.loads((run/'source/config.json').read_text());rows=json.loads((run/'samples.json').read_text());assert len(rows)==64
    record=ROOT/'docs/records';review=json.loads((record/'story-decoding-review.json').read_text());assert review['run']==run.name
    verification=json.loads((record/'story-decoding-verification.json').read_text());assert verification['run']==run.name and verification['all64_samples_and_token_ids_reproduced']
    blind=json.loads((record/'story-decoding-blind.json').read_text());key=json.loads((record/'story-decoding-key.json').read_text())
    assert sorted(blind,key=lambda x:x['label'])==sorted([dict(label=r['label'],prompt=r['prompt'],completion=r['completion']) for r in rows],key=lambda x:x['label'])
    assert key=={r['label']:{k:r[k] for k in ('model_seed','mode','sampling_seed','prompt_index')} for r in rows}
    ratings={r['label']:r for r in review['ratings']};assert len(ratings)==len(review['ratings'])==64 and set(ratings)==set(key)
    for r in rows:
        assert r['prompt']==cfg['prompts'][r['prompt_index']]
        assert 0<=len(r['token_ids'])<=96
        assert (r['stop_reason']=='cap' and len(r['token_ids'])==96 and r['stop_token'] is None) or (r['stop_reason']=='special_token' and r['stop_token'] in (0,1))
        words=re.findall(r"[a-z]+(?:'[a-z]+)?",r['completion'].lower());counts=Counter(zip(words,words[1:],words[2:],words[3:]));n=sum(counts.values())
        m=dict(words=len(words),fourgram_positions=n,unique_fourgrams=len(counts),repeat_fraction=sum(c-1 for c in counts.values())/n if n else 0.)
        assert m==r['metrics'];r['ratings']=ratings[r['label']]
        assert all(type(r['ratings'][d]) is int and r['ratings'][d] in (0,1,2) for d in ('grammar','coherence','premise'))
    def summarize(rs):
        return dict(samples=len(rs),repeat_fraction=statistics.mean(r['metrics']['repeat_fraction'] for r in rs),words=statistics.mean(r['metrics']['words'] for r in rs),tokens=statistics.mean(len(r['token_ids']) for r in rs),empty=sum(not r['completion'].strip() for r in rs),stops=dict(Counter(r['stop_reason'] for r in rs)),ratings={d:statistics.mean(r['ratings'][d] for r in rs) for d in ('grammar','coherence','premise')},joint_full=sum(all(r['ratings'][d]==2 for d in ('grammar','coherence','premise')) for r in rs))
    results={};gates={}
    for seed in cfg['model_seeds']:
        model=[r for r in rows if r['model_seed']==seed];arms={}
        for mode in ('greedy','nucleus'):
            selected=[r for r in model if r['mode']==mode];assert len(selected)==(8 if mode=='greedy' else 24)
            expected={(i,s) for i in range(8) for s in ([None] if mode=='greedy' else cfg['sampling_seeds'])}
            assert {(r['prompt_index'],r['sampling_seed']) for r in selected}==expected
            arms[mode]=summarize(selected)
        arms['sampling_seed_results']={str(s):summarize([r for r in model if r['sampling_seed']==s]) for s in cfg['sampling_seeds']}
        g,n=arms['greedy'],arms['nucleus'];gate=dict(repetition_reduction=g['repeat_fraction']-n['repeat_fraction']>=.05,grammar_retention=n['ratings']['grammar']>=g['ratings']['grammar'],coherence_retention=n['ratings']['coherence']>=g['ratings']['coherence'],premise_retention=n['ratings']['premise']>=g['ratings']['premise'],nonempty=n['empty']==0,length_retention=n['words']>=.8*g['words'])
        gate['adopt_sampling']=all(gate.values());gate['useful_story_milestone']=n['joint_full']>=18
        gates[str(seed)]=gate;results[str(seed)]=arms
    report=dict(run=run.name,results=results,gates=gates,adopt_sampling=all(g['adopt_sampling'] for g in gates.values()),useful_story_milestone=all(g['useful_story_milestone'] for g in gates.values()),weights_changed=False,all_samples_included=True,records_sha256={name:file_digest(record/name) for name in ('story-decoding-review.json','story-decoding-verification.json','story-decoding-blind.json','story-decoding-key.json')},samples_sha256=file_digest(run/'samples.json'),script_sha256=file_digest(Path(__file__)))
    atomic_json(record/'story-decoding-result.json',report);print(json.dumps(report,indent=2))

if __name__=='__main__':main()
