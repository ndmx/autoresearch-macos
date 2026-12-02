"""Matched old/new data comparison with unchanged semantic scorer and fixed gates."""
import argparse,json
from pathlib import Path
from report_smollm2_lora import summarize,digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
TARGET={'own_revisit','recipient_revisit','new_retriever','two_object_redrop'}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,choices=[42,43],required=True);seed=ap.parse_args().seed
    prefix=f'smollm2-lora-mix-seed{seed}';meta=json.loads((REC/(prefix+'-pilot.json')).read_text());assert meta['status']=='completed'
    run=ROOT/'runs'/meta['run'];assert meta['base_before']==meta['base_after'];assert meta['adapter_before']!=meta['adapter_after']
    for file,key in [('source.py','source_sha256'),('protocol.md','protocol_sha256'),('data.json','data_sha256'),('adapter/adapter_model.safetensors','adapter_file_sha256')]:assert digest(run/file)==meta[key]
    for name,h in json.loads((REC/'smollm2-lora-mix-prior-hashes.json').read_text()).items():assert digest(ROOT/name)==h,name
    pack=json.loads((run/'data.json').read_text());outputs={}
    for mode in ['parent','old','adapter']:
        for task,key in [('tracking','evaluation'),('retention','retention')]:
            label=f'{mode}_{task}';rows=json.loads((run/(label+'.json')).read_text());assert len(rows)==len(pack[key])
            for row,expected in zip(rows,pack[key]):assert all(row[k]==v for k,v in expected.items())
            outputs[label]=rows
    prior_path=REC/('smollm2-lora-pilot.json' if seed==42 else 'smollm2-lora-seed43-pilot.json');prior=json.loads(prior_path.read_text());prior_run=ROOT/'runs'/prior['run']
    assert outputs['old_retention']==json.loads((prior_run/'adapter_retention.json').read_text())
    groups={mode:{group:summarize([r for r in outputs[mode+'_tracking'] if group=='all' or (r['category'] in TARGET)==(group=='targeted')]) for group in ['all','original','targeted']} for mode in ['parent','old','adapter']}
    old=groups['old'];new=groups['adapter']
    gates=dict(targeted_answers=new['targeted']['semantic']>=old['targeted']['semantic']+4,targeted_pairs=new['targeted']['complete_pairs']>=old['targeted']['complete_pairs']+2,original_answers=new['original']['semantic']>=old['original']['semantic']-2,original_pairs=new['original']['complete_pairs']>=old['original']['complete_pairs']-1)
    decision=dict(seed=seed,run=meta['run'],groups=groups,gates=gates,tracking_gate=all(gates.values()),retention_status='pending',report_sha256=digest(Path(__file__)),scorer_sha256=digest(ROOT/'scripts/report_smollm2_lora.py'),old_retention_exact_reproduction=True,output_hashes={f:digest(run/(f+'.json')) for f in outputs})
    review=REC/(prefix+'-review.json')
    if review.exists():
        rv=json.loads(review.read_text());assert rv['run']==meta['run'] and rv['outputs_sha256']==digest(run/'adapter_retention.json')
        prior_decision=json.loads((REC/('smollm2-lora-decision.json' if seed==42 else 'smollm2-lora-seed43-decision.json')).read_text());old_ret=prior_decision['retention']['adapter']
        items=rv['ratings'];assert len(items)==8 and all(all(x[k] in [0,1,2] for k in ['grammar','coherence','premise']) for x in items)
        agg={**{k:sum(x[k] for x in items)/8 for k in ['grammar','coherence','premise']},'full':sum(x['coherence']==x['premise']==2 for x in items)}
        retention=agg['full']>=old_ret['full']-1 and all(agg[k]>=old_ret[k]-.25 for k in ['grammar','coherence','premise'])
        decision.update(retention_status='completed',retention={'old':old_ret,'revised':agg},retention_gate=retention,all_gates_pass=all(gates.values()) and retention,review_sha256=digest(review))
    (REC/(prefix+'-decision.json')).write_text(json.dumps(decision,indent=2)+'\n');(REC/(prefix+'-outputs.json')).write_text(json.dumps(dict(run=meta['run'],**outputs),indent=2)+'\n')
    lines=[f'# Revised mix seed{seed}: all outputs','']
    for task in ['tracking','retention']:
        for i,(old,new) in enumerate(zip(outputs['old_'+task],outputs['adapter_'+task])):
            lines += [f'## {task} {i+1}','',old['prompt'],'',f"Expected: {old.get('answer','open continuation')}",'','**Old mix:** '+old['completion'],'','**Revised mix:** '+new['completion'],'']
    (ROOT/f'docs/SMOLLM2_LORA_MIX_SEED{seed}_SAMPLES.md').write_text('\n'.join(lines))
    print('SEED',seed,'GATES',gates)
    for mode in groups:
        for group,s in groups[mode].items():print(mode,group,{k:s[k] for k in ['semantic','total','complete_pairs','by_task','by_entities']})
    print('RETENTION',decision.get('retention'),decision.get('retention_gate'))
if __name__=='__main__':main()
