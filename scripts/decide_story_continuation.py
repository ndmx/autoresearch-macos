"""Apply frozen continuation quality gates without selecting models or samples."""
import json
from pathlib import Path
import re
import statistics
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    d=ROOT/'docs/records';read=lambda n:json.loads((d/n).read_text())
    result=read('story-continuation-result.json');review=read('story-continuation-story-review.json')
    blind=read('story-continuation-blind-stories.json');key=read('story-continuation-story-key.json')
    assert result['run']==review['run'] and len(result['replayed'])==4
    ratings={r['label']:r for r in review['ratings']};texts={r['label']:r for r in blind}
    assert len(ratings)==len(review['ratings'])==64 and set(ratings)==set(texts)==set(key)
    summaries={};gates={}
    for seed in (42,43):
        arms={}
        for phase in ('parent','final'):
            labels=[label for label,k in key.items() if k['run']==f'large-{seed}' and k['checkpoint']==phase]
            assert len(labels)==16 and {key[l]['prompt_index'] for l in labels}==set(range(16))
            values=[]
            for l in labels:
                r=ratings[l];assert all(type(r[x]) is int and r[x] in (0,1,2) for x in ('grammar','coherence','premise'))
                words=re.findall(r"[a-z]+(?:'[a-z]+)?",texts[l]['completion'].lower());grams=list(zip(words,words[1:],words[2:],words[3:]))
                values.append(dict(words=len(words),empty=not texts[l]['completion'].strip(),repeat=(len(grams)-len(set(grams)))/len(grams) if grams else 0.,**{x:r[x] for x in ('grammar','coherence','premise')}))
            arms[phase]={x:statistics.mean(r[x] for r in values) for x in ('words','repeat','grammar','coherence','premise')}
            arms[phase]['empty']=sum(r['empty'] for r in values)
            arms[phase]['joint_full']=sum(all(r[x]==2 for x in ('grammar','coherence','premise')) for r in values)
        a,b=arms['parent'],arms['final'];g=dict(loss=result['comparisons'][str(seed)]['2048']['relative_new_story_nll_reduction']>=.05,coherence=b['coherence']-a['coherence']>=.25,grammar=b['grammar']>=a['grammar'],premise=b['premise']>=a['premise'],repetition=b['repeat']<=a['repeat']+.02,nonempty=b['empty']==0,length=b['words']>=.8*a['words'])
        g['useful_improvement']=all(g.values());g['reliability']=b['joint_full']>=12
        summaries[str(seed)]=arms;gates[str(seed)]=g
    decision=dict(run=result['run'],decision='Require both seeds to pass; keep checkpoints as experimental evidence and do not automatically replace either parent.',next_proposal='Design a checked short-continuation curriculum for preserving actors, objects and goals, with held-out structure and language-retention gates before any further training.',summaries=summaries,gates=gates,useful_story_improvement=all(g['useful_improvement'] for g in gates.values()),reliability=all(g['reliability'] for g in gates.values()),records_sha256={n:file_digest(d/n) for n in ('story-continuation-result.json','story-continuation-story-review.json','story-continuation-blind-stories.json','story-continuation-story-key.json')},script_sha256=file_digest(Path(__file__)))
    atomic_json(d/'story-continuation-decision.json',decision);print(json.dumps(decision,indent=2))

if __name__=='__main__':main()
