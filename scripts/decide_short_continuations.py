"""Apply the frozen two-seed gates, without selecting favorable checkpoints."""
import json
from pathlib import Path
import re
import statistics
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    d=ROOT/'docs/records';load=lambda n:json.loads((d/n).read_text())
    record=load('short-continuations-result.json');key=load('short-continuations-key.json');blind=load('short-continuations-blind.json');review=load('short-continuations-review.json');assert review['run']==record['run']
    ratings={r['label']:r for r in review['ratings']};texts={r['label']:r for r in blind};assert len(ratings)==len(review['ratings'])==144 and set(ratings)==set(texts)==set(key)
    quality={}
    for name in record['evaluations']:
        quality[name]={}
        for domain,n in [('broad',16),('short',8)]:
            labels=[l for l,k in key.items() if k['model']==name and k['domain']==domain];assert len(labels)==n;rows=[]
            for l in labels:
                r=ratings[l];assert all(type(r[k]) is int and r[k] in (0,1,2) for k in ('grammar','coherence','premise'))
                words=re.findall(r"[a-z]+(?:'[a-z]+)?",texts[l]['completion'].lower());grams=list(zip(words,words[1:],words[2:],words[3:]));rows.append(dict(**{k:r[k] for k in ('grammar','coherence','premise')},words=len(words),repeat=(len(grams)-len(set(grams)))/len(grams) if grams else 0.,empty=not texts[l]['completion'].strip()))
            quality[name][domain]={k:statistics.mean(r[k] for r in rows) for k in rows[0]}
    gates={}
    for seed in (42,43):
        names=[f'{a}-{seed}' for a in ('parent','control','targeted')];p,c,t=[record['evaluations'][n] for n in names];pq,cq,tq=[quality[n] for n in names];g={}
        for split in ('combinations','arrangements'):
            g[split+'_preference']=all(t['summary'][split]['all_correct']>=r['summary'][split]['all_correct']+.1 for r in (p,c))
            g[split+'_nll']=t['summary'][split]['positive_nll']<=.95*c['summary'][split]['positive_nll']
        for domain in ('new_stories','pilot_stories'):g[domain+'_retention']=all(t['broad']['losses'][domain]<=1.02*r['broad']['losses'][domain] for r in (p,c))
        for criterion in ('grammar','coherence','premise'):g['broad_'+criterion]=all(tq['broad'][criterion]>=q['broad'][criterion] for q in (pq,cq))
        g['broad_repeat']=all(tq['broad']['repeat']<=q['broad']['repeat']+.02 for q in (pq,cq));g['broad_length']=all(tq['broad']['words']>=.8*q['broad']['words'] for q in (pq,cq));g['nonempty']=tq['broad']['empty']==tq['short']['empty']==0
        for criterion in ('coherence','premise'):g['short_'+criterion]=all(tq['short'][criterion]>=q['short'][criterion]+.25 for q in (pq,cq))
        g['adopt']=all(g.values());gates[str(seed)]=g
    decision=dict(run=record['run'],quality=quality,gates=gates,adopt=all(g['adopt'] for g in gates.values()),records_sha256={n:file_digest(d/n) for n in ('short-continuations-result.json','short-continuations-review.json','short-continuations-blind.json','short-continuations-key.json')},script_sha256=file_digest(Path(__file__)))
    atomic_json(d/'short-continuations-decision.json',decision)
    lines=['# All checked-continuation samples','',f"Run `{record['run']}`. [Protocol and results](SHORT_CONTINUATIONS.md).",'', 'All 144 parent/control/targeted outputs; scores grammar/coherence/premise, each 0–2.','']
    for l in sorted(key,key=lambda l:(key[l]['model'],key[l]['domain'],key[l]['index'])):
        k=key[l];r=ratings[l];s=texts[l];lines += [f"## {k['model']} · {k['domain']} · {k['index']+1}",'',s['prompt'],'','\n'.join('> '+v for v in s['completion'].splitlines()),'',f"Scores: {r['grammar']}/{r['coherence']}/{r['premise']}. {r['note']}",'']
    (ROOT/'docs/SHORT_CONTINUATIONS_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(decision,indent=2))

if __name__=='__main__':main()
