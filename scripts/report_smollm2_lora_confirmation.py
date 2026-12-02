"""Compare seed43 to the preserved seed42 pilot using the original frozen scorer."""
import json
from pathlib import Path
from report_smollm2_lora import summarize,digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def main():
    prior=json.loads((REC/'smollm2-lora-decision.json').read_text())
    first=json.loads((REC/'smollm2-lora-pilot.json').read_text())
    meta=json.loads((REC/'smollm2-lora-seed43-pilot.json').read_text());assert meta['status']=='completed' and meta['seed']==43
    assert meta['data_sha256']==first['data_sha256'] and meta['environment']==first['environment'] and meta['revision']==first['revision']
    assert meta['base_before']==meta['base_after']==first['base_before']
    assert meta['adapter_before']!=meta['adapter_after'] and meta['adapter_before']!=first['adapter_before']
    run=ROOT/'runs'/meta['run'];old=ROOT/'runs'/first['run']
    assert digest(run/'source.py')==meta['source_sha256'] and digest(run/'protocol.md')==meta['protocol_sha256']
    assert digest(run/'data.json')==meta['data_sha256'] and digest(run/'adapter/adapter_model.safetensors')==meta['adapter_file_sha256']
    for name,h in json.loads((REC/'smollm2-lora-seed43-prior-hashes.json').read_text()).items():assert digest(ROOT/name)==h,name
    files=['parent_tracking','adapter_tracking','parent_retention','adapter_retention','adapter_train_sample']
    outputs={f:json.loads((run/(f+'.json')).read_text()) for f in files};pack=json.loads((run/'data.json').read_text())
    for f in ['parent_tracking','parent_retention']:
        assert outputs[f]==json.loads((old/(f+'.json')).read_text()),'Parent changed: '+f
    for f,key in [('adapter_tracking','evaluation'),('adapter_retention','retention'),('adapter_train_sample','train')]:
        rows=pack[key][:16] if f=='adapter_train_sample' else pack[key]
        assert len(rows)==len(outputs[f])
        for expected,actual in zip(rows,outputs[f]):assert all(actual[k]==v for k,v in expected.items())
    parent=summarize(outputs['parent_tracking']);adapter=summarize(outputs['adapter_tracking']);gain=adapter['semantic']-parent['semantic']
    decision=dict(run=meta['run'],seed=43,parent=parent,adapter=adapter,train_sample=summarize(outputs['adapter_train_sample']),tracking_gain_gate=gain>=8 and adapter['semantic']>=24 and adapter['complete_pairs']>=4,retention_review_status='pending',parent_exact_reproduction=True,output_hashes={f:digest(run/(f+'.json')) for f in files},report_sha256=digest(Path(__file__)),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'))
    def errors(summary):return {(x['case_id'],x['task']) for x in summary['scored'] if not x['score']['semantic']}
    e42=errors(prior['adapter']);e43=errors(adapter)
    decision['error_comparison']=dict(shared=sorted(e42&e43),seed42_only=sorted(e42-e43),seed43_only=sorted(e43-e42))
    review=REC/'smollm2-lora-seed43-retention-review.json'
    if review.exists():
        rv=json.loads(review.read_text());assert rv['run']==meta['run'];assert rv['output_sha256']==digest(run/'adapter_retention.json')
        def agg(items):
            assert len(items)==8 and all(all(x[k] in [0,1,2] for k in ['grammar','coherence','premise']) for x in items)
            return {**{k:sum(x[k] for x in items)/8 for k in ['grammar','coherence','premise']},'full':sum(x['coherence']==x['premise']==2 for x in items)}
        a=agg(rv['ratings']);p=prior['retention']['parent'];retention=a['full']>=p['full']-1 and all(a[k]>=p[k]-.25 for k in ['grammar','coherence','premise'])
        decision.update(retention_review_status='completed',retention={'parent':p,'adapter':a},retention_gate=retention,retention_review_sha256=digest(review),two_seed_confirmation=prior['tracking_gain_gate'] and prior['retention_gate'] and decision['tracking_gain_gate'] and retention)
    (REC/'smollm2-lora-seed43-decision.json').write_text(json.dumps(decision,indent=2)+'\n')
    (REC/'smollm2-lora-seed43-outputs.json').write_text(json.dumps(dict(run=meta['run'],**outputs),indent=2)+'\n')
    lines=['# SmolLM2 LoRA seed43: parent and adapter outputs','']
    for task in ['tracking','retention']:
        for i,(p,a) in enumerate(zip(outputs['parent_'+task],outputs['adapter_'+task])):
            lines += [f'## {task} {i+1}','',p['prompt'],'',f"Expected: {p.get('answer','open continuation')}",'','**Parent:** '+p['completion'],'','**Seed43:** '+a['completion'],'']
    (ROOT/'docs/SMOLLM2_LORA_SEED43_SAMPLES.md').write_text('\n'.join(lines))
    print(json.dumps({k:v for k,v in decision.items() if k not in ['parent','adapter','train_sample']},indent=2))
    for name in ['parent','adapter','train_sample']:print(name,{k:v for k,v in decision[name].items() if k!='scored'})
if __name__=='__main__':main()
