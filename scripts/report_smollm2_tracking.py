"""Score frozen tracking outputs and a separately recorded continuation review."""
import json,re,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REC=ROOT/'docs/records'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def normalize(s):return s.strip().rstrip('.!?').strip().lower()
def main():
    pack=json.loads((REC/'smollm2-tracking-cases.json').read_text())
    result=json.loads((REC/'smollm2-tracking-result.json').read_text())
    review=json.loads((REC/'smollm2-tracking-review.json').read_text())
    assert result['status']=='completed' and result['weights_before']==result['weights_after']
    assert result['baseline_sha256']==digest(REC/'smollm2-tracking-cases.json')
    assert result['source_sha256']==digest(ROOT/'scripts/eval_smollm2_tracking.py')
    assert len(result['stories'])==len(pack['prompts'])==32
    assert set(review)=={c['id'] for c in pack['cases']}
    answers={};archive=['# SmolLM2 fresh tracking: all outputs','']
    for prompt,output in zip(pack['prompts'],result['stories']):
        assert prompt['prompt']==output['prompt']
        if prompt['task']=='answer':
            answers[prompt['case_id']]=dict(correct=normalize(output['completion'])==normalize(prompt['expected']),expected=prompt['expected'],actual=output['completion'])
        archive += [f"## {prompt['case_id']}: {prompt['task']}",'',prompt['prompt'],'','**Output:**', '',output['completion'],'']
        if prompt['task']=='continuation':archive += [f"Review: {review[prompt['case_id']]}",'']
    pairs={pair:all(answers[c['id']]['correct'] for c in pack['cases'] if c['pair']==pair) for pair in {c['pair'] for c in pack['cases']}}
    categories={cat:sum(answers[c['id']]['correct'] for c in pack['cases'] if c['category']==cat) for cat in {c['category'] for c in pack['cases']}}
    n=sum(x['correct'] for x in answers.values());pair_n=sum(pairs.values());cont=sum(x['pass'] for x in review.values())
    decision=dict(run=result['run'],answer_correct=n,answer_total=16,pairs_correct=pair_n,pairs_total=8,continuations_pass=cont,continuations_total=16,answer_gate=n>=14 and pair_n>=7,continuation_gate=cont>=14,answers=answers,pairs=pairs,categories_out_of_four=categories,median_tokens_per_second=result['median_tokens_per_second'],max_driver_bytes=max(x['driver'] for x in result['memory']),replayed=result['replayed_stories'],no_cache_argmax_mismatches=result['no_cache_argmax_mismatches'],record_hashes={f:digest(REC/f) for f in ('smollm2-tracking-cases.json','smollm2-tracking-result.json','smollm2-tracking-review.json')},report_sha256=digest(Path(__file__)))
    (REC/'smollm2-tracking-decision.json').write_text(json.dumps(decision,indent=2)+'\n')
    (ROOT/'docs/SMOLLM2_TRACKING_SAMPLES.md').write_text('\n'.join(archive))
    print(json.dumps(decision,indent=2))
if __name__=='__main__':main()
