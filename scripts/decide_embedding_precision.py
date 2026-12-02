"""Apply predeclared precision gates and publish all final samples."""
import json
from pathlib import Path
import re
import statistics
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    d=ROOT/'docs/records';read=lambda n:json.loads((d/n).read_text())
    result=read('embedding-precision-result.json');review=read('embedding-precision-review.json');blind=read('embedding-precision-blind.json');key=read('embedding-precision-key.json')
    assert result['run']==review['run'];ratings={r['label']:r for r in review['ratings']};texts={r['label']:r for r in blind}
    assert len(ratings)==len(review['ratings'])==64 and set(ratings)==set(texts)==set(key)
    summaries={};gates={}
    for name in result['results']:
        labels=[l for l,k in key.items() if k['run']==name];assert len(labels)==16 and {key[l]['prompt_index'] for l in labels}==set(range(16));values=[]
        for l in labels:
            r=ratings[l];assert all(type(r[k]) is int and r[k] in (0,1,2) for k in ('grammar','coherence','premise'))
            words=re.findall(r"[a-z]+(?:'[a-z]+)?",texts[l]['completion'].lower());grams=list(zip(words,words[1:],words[2:],words[3:]))
            values.append(dict(words=len(words),repeat=(len(grams)-len(set(grams)))/len(grams) if grams else 0.,empty=not texts[l]['completion'].strip(),**{k:r[k] for k in ('grammar','coherence','premise')}))
        summaries[name]={k:statistics.mean(v[k] for v in values) for k in ('words','repeat','grammar','coherence','premise')};summaries[name]['empty']=sum(v['empty'] for v in values)
        summaries[name]['joint_full']=sum(all(v[k]==2 for k in ('grammar','coherence','premise')) for v in values)
    for seed in (42,43):
        b=result['results'][f'bf16-{seed}'];f=result['results'][f'fp32-{seed}'];bs=summaries[f'bf16-{seed}'];fs=summaries[f'fp32-{seed}']
        g=dict(numerical_diagnosis=b['rounding']['unchanged_fraction_of_shadow_changes']>=.10 and f['rounding']['unchanged_fraction_of_shadow_changes']<=.01,new_loss_retention=f['final']['new_stories']<=1.01*b['final']['new_stories'],pilot_loss_retention=f['final']['pilot_stories']<=1.01*b['final']['pilot_stories'],grammar=fs['grammar']>=bs['grammar'],coherence=fs['coherence']>=bs['coherence'],premise=fs['premise']>=bs['premise'],repetition=fs['repeat']<=bs['repeat']+.02,nonempty=fs['empty']==0,length=fs['words']>=.8*bs['words'])
        g['adopt_fp32']=all(g.values());g['useful_story_improvement']=g['adopt_fp32'] and fs['coherence']-bs['coherence']>=.25;gates[str(seed)]=g
    decision=dict(run=result['run'],summaries=summaries,gates=gates,numerical_diagnosis=all(g['numerical_diagnosis'] for g in gates.values()),adopt_fp32=all(g['adopt_fp32'] for g in gates.values()),useful_story_improvement=all(g['useful_story_improvement'] for g in gates.values()),records_sha256={n:file_digest(d/n) for n in ('embedding-precision-result.json','embedding-precision-review.json','embedding-precision-blind.json','embedding-precision-key.json')},script_sha256=file_digest(Path(__file__)))
    atomic_json(d/'embedding-precision-decision.json',decision)
    lines=['# All embedding-precision story samples','',f"Run `{result['run']}`. [Protocol/results](EMBEDDING_PRECISION.md). All64 outputs included.",'','Review scores: grammar / coherence / premise, each0–2.','']
    for l in sorted(key,key=lambda l:(key[l]['run'],key[l]['prompt_index'])):
        k=key[l];t=texts[l];r=ratings[l];lines += [f"## {k['run']} · prompt {k['prompt_index']+1}",'',t['prompt'],'','\n'.join('> '+line for line in t['completion'].splitlines()),'',f"Review: {r['grammar']} / {r['coherence']} / {r['premise']}. {r['note']}",'']
    (ROOT/'docs/EMBEDDING_PRECISION_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(decision,indent=2))

if __name__=='__main__':main()
