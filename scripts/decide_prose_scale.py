"""Apply the predeclared size and absolute prose-quality gates."""
import json
from pathlib import Path
import re
import statistics
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json


def main():
    d=ROOT/'docs/records';load=lambda n:json.loads((d/n).read_text());record=load('prose-scale-result.json');review=load('prose-scale-review.json');blind=load('prose-scale-blind.json');key=load('prose-scale-key.json');assert review['run']==record['run']
    ratings={r['label']:r for r in review['ratings']};texts={r['label']:r for r in blind};assert len(ratings)==len(review['ratings'])==96 and set(ratings)==set(key)==set(texts)
    quality={}
    for name in record['results']:
        quality[name]={}
        for category,n in [('fresh',16),('old',8),('all',24)]:
            labels=[l for l in key if key[l]['model']==name and (category=='all' or texts[l]['category']==category)];assert len(labels)==n;rows=[]
            for l in labels:
                r=ratings[l];assert all(type(r[k]) is int and r[k] in (0,1,2) for k in ('grammar','coherence','premise'))
                words=re.findall(r"[a-z]+(?:'[a-z]+)?",texts[l]['completion'].lower());grams=list(zip(words,words[1:],words[2:],words[3:]));rows.append(dict(**{k:r[k] for k in ('grammar','coherence','premise')},words=len(words),repeat=(len(grams)-len(set(grams)))/len(grams) if grams else 0.,empty=not texts[l]['completion'].strip(),consistent=r['coherence']==r['premise']==2))
            quality[name][category]={k:statistics.mean(r[k] for r in rows) for k in rows[0]};quality[name][category]['consistent_count']=sum(r['consistent'] for r in rows)
    gates={};useful={}
    for seed in (42,43):
        small=record['results'][f'small-{seed}'];large=record['results'][f'large-{seed}'];sq=quality[f'small-{seed}']['fresh'];lq=quality[f'large-{seed}']['fresh'];g={}
        for domain in ('new_stories','pilot_stories'):g[domain]=small['evaluations']['4096']['losses'][domain]<=1.05*large['evaluations']['4096']['losses'][domain]
        for k in ('grammar','coherence','premise'):g[k]=sq[k]>=lq[k]-.125
        g['repeat']=sq['repeat']<=lq['repeat']+.02;g['nonempty']=quality[f'small-{seed}']['all']['empty']==0;g['length']=sq['words']>=.8*lq['words'];g['time']=small['training_seconds']<=large['training_seconds'];g['prefer_small']=all(g.values());gates[str(seed)]=g
    for name,q in quality.items():
        f=q['fresh'];useful[name]=f['grammar']>=1.75 and f['coherence']>=1.25 and f['premise']>=1.25 and f['consistent_count']>=12 and f['repeat']<=.05
    decision=dict(run=record['run'],quality=quality,gates=gates,prefer_small=all(g['prefer_small'] for g in gates.values()),useful_by_model=useful,useful_by_size={arm:all(useful[f'{arm}-{s}'] for s in (42,43)) for arm in ('small','large')},script_sha256=file_digest(Path(__file__)),records_sha256={n:file_digest(d/n) for n in ('prose-scale-result.json','prose-scale-review.json','prose-scale-blind.json','prose-scale-key.json')})
    atomic_json(d/'prose-scale-decision.json',decision)
    lines=['# All prose size-comparison samples','',f"Run `{record['run']}`. [Protocol and results](PROSE_SCALE.md).",'', 'All96 outputs; scores grammar/coherence/premise, each0–2.','']
    for l in sorted(key,key=lambda l:(key[l]['model'],key[l]['index'])):
        k=key[l];r=ratings[l];s=texts[l];lines += [f"## {k['model']} · {s['category']} · {k['index']+1}",'',s['prompt'],'','\n'.join('> '+x for x in s['completion'].splitlines()),'',f"Scores: {r['grammar']}/{r['coherence']}/{r['premise']}. {r['note']}",'']
    (ROOT/'docs/PROSE_SCALE_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(decision,indent=2))

if __name__=='__main__':main()
