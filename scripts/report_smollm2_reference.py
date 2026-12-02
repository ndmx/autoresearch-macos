"""Aggregate saved rubric ratings and publish every reference output."""
import json,re,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json

def main():
    d=ROOT/'docs/records';result=json.loads((d/'smollm2-reference-result.json').read_text());review=json.loads((d/'smollm2-reference-review.json').read_text());old=json.loads((d/'prose-scale-decision.json').read_text())
    assert result['status']=='completed' and review['run']==result['run']
    for n,h in result['inputs'].items():assert file_digest(Path(n))==h
    run=ROOT/'runs'/result['run']
    assert file_digest(run/'source.py')==result['source_sha256'] and file_digest(run/'protocol.md')==result['protocol_sha256']
    assert file_digest(run/'stories.json')==result['outputs_sha256'] and json.loads((run/'stories.json').read_text())==result['stories']
    assert file_digest(d/'prose-scale-blind.json')==result['baseline_sha256']
    assert result['weights_before']==result['weights_after'] and result['replayed_stories']==24
    for n,h in old['records_sha256'].items():assert file_digest(d/n)==h
    ratings={r['index']:r for r in review['ratings']};assert len(ratings)==len(review['ratings'])==24 and set(ratings)==set(range(24))
    groups={}
    for group in ('fresh','old','all','fresh_prefix60'):
        rows=[]
        for i,s in enumerate(result['stories']):
            if group.startswith('fresh') and s['category']!='fresh':continue
            if group=='old' and s['category']!='old':continue
            prefix=group=='fresh_prefix60';score=ratings[i]['prefix60'] if prefix else ratings[i]
            assert all(type(score[k]) is int and score[k] in (0,1,2) for k in ('grammar','coherence','premise'))
            words=re.findall(r"[a-z]+(?:'[a-z]+)?",(s['prefix60'] if prefix else s['completion']).lower());grams=list(zip(words,words[1:],words[2:],words[3:]))
            rows.append(dict(**{k:score[k] for k in ('grammar','coherence','premise')},words=len(words),repeat=(len(grams)-len(set(grams)))/len(grams) if grams else 0,consistent=score['coherence']==score['premise']==2,empty=not words))
        groups[group]={k:statistics.mean(r[k] for r in rows) for k in rows[0]};groups[group]['count']=len(rows);groups[group]['consistent_count']=sum(r['consistent'] for r in rows)
    f=groups['fresh'];gates=dict(grammar=f['grammar']>=1.75,coherence=f['coherence']>=1.25,premise=f['premise']>=1.25,consistent_count=f['consistent_count']>=12,repeat=f['repeat']<=.05)
    previous=json.loads((d/'tinystories-larger-reference-decision.json').read_text());pf=previous['quality']['fresh']
    improvement=dict(consistent_count=f['consistent_count']>=pf['consistent_count']+3,repeat=f['repeat']<=pf['repeat']+.02,**{k:f[k]>=pf[k] for k in ('grammar','coherence','premise')})
    def swap_bytes(text):
        m=re.search(r'used = ([0-9.]+)([MG])',text);assert m;return float(m[1])*({'M':1024**2,'G':1024**3}[m[2]])
    memory=dict(max_driver=max(v['driver'] for v in result['memory']),peak_rss=max(v['peak_rss'] for v in result['memory']),median_tokens_per_second=result['median_tokens_per_second'],swap_growth_bytes=swap_bytes(result['swap_after'])-swap_bytes(result['swap_before']))
    comfort=dict(driver=memory['max_driver']<=6*1024**3,rss=memory['peak_rss']<=8*1024**3,speed=memory['median_tokens_per_second']>=10,swap=memory['swap_growth_bytes']<=256*1024**2)
    decision=dict(memory=memory,comfort=comfort,comfortable_for_tested_workload=all(comfort.values()),previous_reference=previous['quality'],improvement=improvement,clear_improvement=all(improvement.values()),run=result['run'],quality=groups,gates=gates,passes_single_checkpoint_gate=all(gates.values()),historical_fresh={n:v['fresh'] for n,v in old['quality'].items()},record_hashes={n:file_digest(d/n) for n in ('smollm2-reference-result.json','smollm2-reference-review.json','prose-scale-decision.json','tinystories-larger-reference-decision.json')},script_sha256=file_digest(Path(__file__)))
    atomic_json(d/'smollm2-reference-decision.json',decision)
    lines=['# All SmolLM2 reference samples','','[Protocol and results](SMOLLM2_REFERENCE.md). Scores: grammar/coherence/premise, each 0–2.','']
    for i,s in enumerate(result['stories']):
        score=ratings[i];lines += [f"## {i+1}: {s['category']}",'',s['prompt'],'','\n'.join('> '+line for line in s['completion'].splitlines()),'',f"Scores {score['grammar']}/{score['coherence']}/{score['premise']}. {score['note']}",'']
        if s['category']=='fresh':lines += ['60-word sensitivity excerpt:','',s['prefix60'],'',f"Scores {score['prefix60']['grammar']}/{score['prefix60']['coherence']}/{score['prefix60']['premise']}. {score['prefix60']['note']}",'']
    (ROOT/'docs/SMOLLM2_REFERENCE_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(decision,indent=2))

if __name__=='__main__':main()
