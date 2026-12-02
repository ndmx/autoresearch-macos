"""Compare reviewed training-pair fit with the verified held-out result."""
import json
from pathlib import Path
from report_small_state_pairs import pair_metrics
from report_smollm2_lora import digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def main():
 ep=REC/'small-state-fit-evaluation.json';ev=json.loads(ep.read_text());assert ev['status']=='completed';run=ROOT/'runs'/ev['run'];data=json.loads((run/'data.json').read_text());v=ev['outputs']['repair'];rows=v['rows']
 for file,key in [('source.py','source_sha256'),('data.json','data_sha256'),('protocol.md','protocol_sha256')]:assert digest(run/file)==ev[key]
 assert digest(run/'repair.json')==v['sha256'] and v['weights_before']==v['weights_after'];assert len(rows)==48
 for r,w in zip(rows,data['rows']):assert all(r[k]==x for k,x in w.items())
 training=json.loads((REC/'small-state-pairs-data.json').read_text());lookup={r['id']:r for r in training['groups']['story'] if r.get('category')=='state_pair'}
 for r in rows:assert r['prompt']==lookup[r['id']]['prompt'] and r['answer']==lookup[r['id']]['answer']
 rp=REC/'small-state-fit-review.json';review=json.loads(rp.read_text());assert review['evaluation_sha256']==digest(ep);fit=pair_metrics(rows,review['ratings'])
 heldpath=REC/'small-state-pairs-evaluation.json';held=json.loads(heldpath.read_text());hr=json.loads((REC/'small-state-pairs-generation-review.json').read_text());assert hr['evaluation_sha256']==digest(heldpath);assert held['adapter_sha256']==ev['adapter_sha256'] and held['selected_step']==ev['selected_step'];hrows=[r for r in held['outputs']['repair']['rows'] if r['kind']=='paired_generation'];heldscore=pair_metrics(hrows,hr['pairs']['repair'])
 gap=fit['pairs_correct']-heldscore['pairs_correct'];interpretation='strong training fit; poor transfer' if fit['pairs_correct']>=20 and gap>=10 else 'substantial training-fit failure also present' if fit['pairs_correct']<=12 else 'mixed training-fit and transfer limitations'
 result=dict(training=fit,held_out=heldscore,gap_pairs=gap,interpretation=interpretation,evaluation_sha256=digest(ep),review_sha256=digest(rp),held_out_evaluation_sha256=digest(heldpath),same_checkpoint=True,weights_unchanged=True,source_sha256=digest(Path(__file__)))
 (REC/'small-state-fit-decision.json').write_text(json.dumps(result,indent=2)+'\n');lines=['# Training-fit diagnostic outputs','']
 for row,rating in zip(rows,review['ratings']):lines += [f'## {row["id"]}','',row['prompt'],'',row['completion'],'','Training target: '+row['answer'],'','State correct: '+str(rating['state_correct'])+'. '+rating['note'],'']
 (ROOT/'docs/SMALL_STATE_FIT_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
