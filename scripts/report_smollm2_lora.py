"""Frozen exact/semantic scoring; full artifact export and later retention review."""
import json,re,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def score(row):
    text=row['completion'].strip().rstrip('.!?').strip().lower()
    semantic=re.sub(r'\bno[ -]one\b','nobody',text)
    hits={c.lower() for c in row['choices'] if re.search(r'(?<!\w)'+re.escape(c.lower())+r'(?!\w)',semantic)}
    # Conservative: negated/conditional candidates do not count as factual answers.
    negated=bool(re.search(r'\b(?:not|isn.t|wasn.t|might|maybe|perhaps|if)\b',semantic))
    return dict(exact=text==row['answer'].lower(),format_valid=text in {c.lower() for c in row['choices']},semantic=hits=={row['answer'].lower()} and not negated,candidates=sorted(hits))
def summarize(rows):
    scores=[score(r) for r in rows]
    cases={r['case_id']:[] for r in rows};pairs={r['pair']:[] for r in rows}
    for r,s in zip(rows,scores):cases[r['case_id']].append(s['semantic']);pairs[r['pair']].append(s['semantic'])
    return dict(total=len(rows),exact=sum(s['exact'] for s in scores),semantic=sum(s['semantic'] for s in scores),format_valid=sum(s['format_valid'] for s in scores),complete_stories=sum(all(v) for v in cases.values()),complete_pairs=sum(all(v) for v in pairs.values()),by_task={t:dict(correct=sum(s['semantic'] for r,s in zip(rows,scores) if r['task']==t),total=sum(r['task']==t for r in rows)) for t in ['location','holder']},by_entities={t:dict(correct=sum(s['semantic'] for r,s in zip(rows,scores) if r['entity_group']==t),total=sum(r['entity_group']==t for r in rows)) for t in {r['entity_group'] for r in rows}},scored=[dict(**r,score=s) for r,s in zip(rows,scores)])
def main():
    meta=json.loads((REC/'smollm2-lora-pilot.json').read_text());assert meta['status']=='completed'
    run=ROOT/'runs'/meta['run'];assert digest(run/'source.py')==meta['source_sha256'];assert digest(run/'data.json')==meta['data_sha256'];assert meta['base_before']==meta['base_after'] and meta['adapter_before']!=meta['adapter_after']
    assert digest(run/'adapter/adapter_model.safetensors')==meta['adapter_file_sha256']
    files=['parent_tracking','adapter_tracking','parent_retention','adapter_retention','adapter_train_sample'];outputs={f:json.loads((run/(f+'.json')).read_text()) for f in files}
    pack=json.loads((run/'data.json').read_text())
    for f,expected in [('parent_tracking',pack['evaluation']),('adapter_tracking',pack['evaluation']),('parent_retention',pack['retention']),('adapter_retention',pack['retention']),('adapter_train_sample',pack['train'][:16])]:
        assert len(outputs[f])==len(expected)
        for out,row in zip(outputs[f],expected):assert all(out[k]==v for k,v in row.items())
    parent=summarize(outputs['parent_tracking']);adapter=summarize(outputs['adapter_tracking'])
    decision=dict(run=meta['run'],parent=parent,adapter=adapter,train_sample=summarize(outputs['adapter_train_sample']),tracking_gain_gate=adapter['semantic']>=24 and adapter['semantic']-parent['semantic']>=8 and adapter['complete_pairs']>=4,retention_review_status='pending',output_hashes={f:digest(run/(f+'.json')) for f in files},report_sha256=digest(Path(__file__)))
    review=REC/'smollm2-lora-retention-review.json'
    if review.exists():
        rv=json.loads(review.read_text());assert rv['run']==meta['run'];ratings=rv['ratings'];assert set(ratings)=={'parent','adapter'}
        def aggregate(items):
            assert len(items)==8 and all(all(x[k] in [0,1,2] for k in ['grammar','coherence','premise']) for x in items)
            return {**{k:sum(x[k] for x in items)/8 for k in ['grammar','coherence','premise']},'full':sum(x['coherence']==x['premise']==2 for x in items)}
        agg={k:aggregate(v) for k,v in ratings.items()};decision.update(retention_review_status='completed',retention=agg,retention_gate=agg['adapter']['full']>=agg['parent']['full']-1 and all(agg['adapter'][k]>=agg['parent'][k]-.25 for k in ['grammar','coherence','premise']),retention_review_sha256=digest(review))
    atomic=REC/'smollm2-lora-decision.json';atomic.write_text(json.dumps(decision,indent=2)+'\n')
    (REC/'smollm2-lora-outputs.json').write_text(json.dumps(dict(run=meta['run'],**outputs),indent=2)+'\n')
    lines=['# SmolLM2 LoRA: parent and adapter outputs','']
    for task in ['tracking','retention']:
        for i,(p,a) in enumerate(zip(outputs['parent_'+task],outputs['adapter_'+task])):
            lines += [f'## {task} {i+1}','',p['prompt'],'',f"Expected: {p.get('answer','open continuation')}",'','**Parent:** '+p['completion'],'','**Adapter:** '+a['completion'],'']
    (ROOT/'docs/SMOLLM2_LORA_SAMPLES.md').write_text('\n'.join(lines))
    print(json.dumps({k:v for k,v in decision.items() if k not in ['parent','adapter','train_sample']},indent=2))
    for name in ['parent','adapter','train_sample']:print(name,{k:v for k,v in decision[name].items() if k!='scored'})
if __name__=='__main__':main()
