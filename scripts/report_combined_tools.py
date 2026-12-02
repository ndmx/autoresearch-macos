"""Frozen paired comparison; explicit manual review is required for prose."""
import json
from model_tools import ROOT
from run_support import atomic_json,file_digest
from run_combined_tools import score

def main():
    records=ROOT/'docs/records';arms={};hashes={}
    for arm in ['baseline','trained','combined']:
        ref=json.loads((records/f'combined-tools-{arm}.json').read_text());p=ROOT/'runs'/ref['run']/'run.json';assert ref['status']=='completed' and file_digest(p)==ref['sha256'];arms[arm]=json.loads(p.read_text());hashes[arm]=ref['sha256']
    review=json.loads((records/'combined-tools-review.json').read_text());assert review['run_hashes']==hashes
    corrected_path=records/'combined-tools-corrected-eval.json'
    correction=json.loads((records/'combined-tools-label-correction.json').read_text());assert file_digest(corrected_path)==correction['corrected_sha256']
    corrected={r['id']:r for r in json.loads(corrected_path.read_text())}
    for m in arms.values():
        for x in m['outputs']:
            if x['split']=='eval':x.update(score(corrected[x['id']],x))
    metrics={};by={} 
    for arm,m in arms.items():
        by[arm]={(x['split'],x['id']):x for x in m['outputs']};assert len(by[arm])==112
        fresh=[x for x in m['outputs'] if x['split']=='eval']
        metrics[arm]=dict(correct=sum(x['correct'] for x in fresh),categories={c:dict(correct=sum(x['correct'] for x in fresh if x['category']==c),total=sum(x['category']==c for x in fresh)) for c in ['calculator','history','no_tool','clarify']},first_request_exact=sum(x.get('first_request_exact') is True for x in fresh),unnecessary_calls=sum(x.get('unnecessary_calls',0) for x in fresh),tool_errors=sum(x.get('tool_errors',0) for x in fresh),route_correct=sum(x.get('route_correct') is True for x in fresh) if arm=='combined' else None,retention=sum(x['correct'] for x in m['outputs'] if x['split']=='retention'),objective=sum(x['correct'] is True for x in m['outputs'] if x['split']=='regression'),fresh_tokens=sum(x['tokens'] for x in fresh),fresh_seconds=sum(x['seconds'] for x in fresh),seconds=m['seconds'],peak_gib=max(x['active_gib'] for x in m['memory']),rss_gib=max(x['rss_gib'] for x in m['memory']),swap_growth_mib=max(x['swap_growth_mib'] for x in m['memory']))
    stronger=max(['baseline','trained'],key=lambda a:metrics[a]['correct']);combined=metrics['combined'];ceil=metrics[stronger]['correct']>=39
    fixes=[k[1] for k in by[stronger] if k[0]=='eval' and not by[stronger][k]['correct'] and by['combined'][k]['correct']]
    losses=[k[1] for k in by[stronger] if k[0]=='eval' and by[stronger][k]['correct'] and not by['combined'][k]['correct']]
    preservation=[list(k) for k,x in by['baseline'].items() if k[0]!='eval' and x['correct'] is True and by['combined'][k]['correct'] is not True]
    gates=dict(total=combined['correct']>=36,categories=all(v['correct']>=(14 if c=='history' else 7) for c,v in combined['categories'].items()),gain=combined['correct']>=metrics[stronger]['correct'] if ceil else len(fixes)-len(losses)>=2,preservation=not preservation,prose=review['combined_no_material_degradation'],clarification_review=review['successful_clarifications_valid'])
    out=dict(status='completed',label_correction=correction,metrics=metrics,stronger_individual=stronger,ceiling=ceil,fixes=fixes,regressions=losses,preservation_losses=preservation,gates=gates,accepted=all(gates.values()),runs={k:v['run'] for k,v in arms.items()},review=review)
    atomic_json(records/'combined-tools-results.json',out);print(json.dumps({k:v for k,v in out.items() if k!='review'},indent=2))
if __name__=='__main__':main()
