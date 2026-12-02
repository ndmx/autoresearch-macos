"""Apply the predeclared gates to verified results and saved subjective ratings."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    records=ROOT/'docs/records'
    read=lambda name:json.loads((records/name).read_text())
    result=read('story-scale-result.json');review=read('story-scale-story-review.json')
    key=read('story-scale-story-key.json');blind=read('story-scale-blind-stories.json')
    assert result['run']==review['run']
    assert len(result['replayed'])==8 and len(set(result['replayed']))==8
    ratings={r['label']:r for r in review['ratings']}
    assert len(ratings)==len(review['ratings'])==32
    assert set(ratings)==set(key)=={s['label'] for s in blind}
    domains=('grammar','coherence','nonrepetition');means={};counts={}
    for name in result['results']:
        values=[ratings[label] for label,k in key.items() if k['run']==name]
        assert len(values)==8
        assert {k['prompt_index'] for k in key.values() if k['run']==name}==set(range(8))
        assert all(type(r[d]) is int and r[d] in (0,1,2) for r in values for d in domains)
        means[name]={d:sum(r[d] for r in values)/8 for d in domains}
        counts[name]={d:sum(r[d]==2 for r in values) for d in domains}
    gates={}
    for seed in (42,43):
        small=means[f'small-{seed}'];large=means[f'large-{seed}'];full=counts[f'large-{seed}']
        g=dict(loss=result['comparisons'][str(seed)]['1024']['relative_new_story_nll_reduction']>=.10,
               coherence_gain=large['coherence']-small['coherence']>=.5,
               grammar_retention=large['grammar']>=small['grammar'],
               nonrepetition_retention=large['nonrepetition']>=small['nonrepetition'])
        g['promising_language_improvement']=all(g.values())
        g['coherence_milestone']=full['coherence']>=6 and full['grammar']>=6
        gates[str(seed)]=g
    passed=all(g['promising_language_improvement'] for g in gates.values())
    milestone=all(g['coherence_milestone'] for g in gates.values())
    decision=dict(run=result['run'],means_out_of_two=means,full_score_counts_out_of_eight=counts,gates=gates,
                  promising_language_improvement=passed,coherence_milestone=milestone,
                  decision=('Retain broader-data checkpoints as promising story-language baselines.' if passed else 'Do not declare a promising language improvement under the fixed gates; retain results for diagnosis.'),
                  limits=['Corpus size, source coverage and repetition filtering change together.',
                          'Eight greedy prompts per model and a single subjective reviewer; not a strong blinded benchmark.',
                          'Story-only fresh training, not a retained-task or general-assistant comparison.',
                          'Common new-story loss scores 65536 targets, not the entire 2000-story validation pool.'],
                  records_sha256={n:file_digest(records/n) for n in ('story-scale-result.json','story-scale-story-review.json','story-scale-story-key.json','story-scale-blind-stories.json')},
                  decision_script_sha256=file_digest(Path(__file__)))
    atomic_json(records/'story-scale-decision.json',decision);print(json.dumps(decision,indent=2))

if __name__=='__main__':main()
