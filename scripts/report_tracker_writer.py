"""Audit raw writer quality separately from deterministic delivery guarantees."""
import json
from pathlib import Path
from report_smollm2_lora import digest
from tracker_guided_writer import track,plan,deliver,validate_text,goal_met
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def main():
 ep=REC/'tracker-writer-evaluation.json';ev=json.loads(ep.read_text());assert ev['status']=='completed';run=ROOT/'runs'/ev['run'];data=json.loads((run/'data.json').read_text())
 for f,k in [('source.py','source_sha256'),('data.json','data_sha256'),('protocol.md','protocol_sha256'),('engine.py','engine_sha256')]:assert digest(run/f)==ev[k]
 assert digest(ROOT/'scripts/tracker_guided_writer.py')==ev['engine_sha256']
 rp=REC/'tracker-writer-review.json';review=json.loads(rp.read_text());assert review['evaluation_sha256']==digest(ep);scores={};lines=['# Tracker-guided writer: raw and delivered outputs',''];delivered_count=0
 for label in ['baseline','guided']:
  out=ev['outputs'][label];assert digest(run/(label+'.json'))==out['sha256'] and out['weights_before']==out['weights_after'];rows=out['rows'];ratings=review['raw'][label];assert len(rows)==len(ratings)==len(data['cases'])==16
  accepted=0;valid=0;false_reject=0
  for row,case,r in zip(rows,data['cases'],ratings):
   assert all(row[k]==v for k,v in case.items());assert r['id']==row['id'] and all(type(r[k]) is bool for k in ['state_correct','readable'])
   assert track(case)==case['verified_state'] and plan(track(case))==case['verified_plan'];delivery=deliver(case,row['completion']);assert row['delivery']==delivery
   parsed,final=validate_text(track(case),delivery['text']);assert goal_met(final);valid+=1;accepted+=delivery['source']=='model';false_reject+=r['state_correct'] and delivery['source']!='model'
   lines += [f'## {label}: {row["id"]}','',row['story'],'','Raw: '+row['completion'],'','State-correct: '+str(r['state_correct'])+'; readable: '+str(r['readable'])+'. '+r['note'],'','Delivered ('+delivery['source']+'): '+delivery['text'],'','Fallback reason: '+str(delivery['fallback_reason']),'']
  scores[label]=dict(raw_state_correct=sum(r['state_correct'] for r in ratings),raw_readable=sum(r['readable'] for r in ratings),total=16,accepted_model=accepted,fallbacks=16-accepted,semantically_correct_but_rejected=false_reject,delivered_symbolically_valid=valid)
 for row,r in zip(ev['outputs']['guided']['rows'],review['delivered']):
  assert r['id']==row['id'] and type(r['readable']) is bool;delivered_count+=r['readable']
 assert len(review['delivered'])==16
 a,b=scores['baseline'],scores['guided'];gates=dict(raw_gain=b['raw_state_correct']>=a['raw_state_correct']+4,raw_readability_retention=b['raw_readable']>=a['raw_readable'],hybrid_validity=b['delivered_symbolically_valid']==16,model_usefulness=b['accepted_model']>=8)
 result=dict(scores=scores,guided_delivered_readable=delivered_count,gates=gates,all_gates_pass=all(gates.values()),evaluation_sha256=digest(ep),review_sha256=digest(rp),source_sha256=digest(Path(__file__)),limitation='Structured-event deterministic support and closed grammar; not a learned tracker or arbitrary-prose verifier.')
 (REC/'tracker-writer-decision.json').write_text(json.dumps(result,indent=2)+'\n');(ROOT/'docs/TRACKER_GUIDED_WRITER_SAMPLES.md').write_text('\n'.join(lines));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
