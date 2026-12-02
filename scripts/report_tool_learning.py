"""Paired metrics and predeclared adoption gates, plus explicit human prose review."""
import json
from model_tools import ROOT
from run_support import atomic_json,file_digest

def main():
    records=ROOT/'docs/records';arms={}
    for arm in ['baseline','trained']:
        ref=json.loads((records/f'tool-learning-{arm}.json').read_text());p=ROOT/'runs'/ref['run']/'run.json'
        assert ref['status']=='completed' and file_digest(p)==ref['sha256']
        m=json.loads(p.read_text());assert m['status']=='completed';arms[arm]=m
    review=json.loads((records/'tool-learning-prose-review.json').read_text())
    for arm in arms:assert review['run_hashes'][arm]==file_digest(ROOT/'runs'/arms[arm]['run']/'run.json')
    metrics={}
    for arm,m in arms.items():
        outputs=m['outputs'];fresh=[x for x in outputs if x['split']=='eval'];objective=[x for x in outputs if x['split']=='regression' and x['correct'] is not None]
        metrics[arm]=dict(fresh=sum(x['correct'] for x in fresh),categories={k:dict(correct=sum(x['correct'] for x in fresh if x['category']==k),total=sum(x['category']==k for x in fresh)) for k in ['calculator','history','no_tool','clarify']},first_request_exact=sum(x.get('first_request_exact') is True for x in fresh),tool_errors=sum(x.get('tool_errors',0) for x in fresh),unnecessary_calls=sum(x.get('unnecessary_calls',0) for x in fresh),retention=sum(x['correct'] for x in outputs if x['split']=='retention'),objective=sum(x['correct'] for x in objective),peak_gib=max(x['active_gib'] for x in m['memory']),rss_gib=max(x['rss_gib'] for x in m['memory']),swap_growth_mib=max(x['swap_growth_mib'] for x in m['memory']),seconds=m['seconds'])
    a={(x['split'],x['id']):x for x in arms['baseline']['outputs']};b={(x['split'],x['id']):x for x in arms['trained']['outputs']};assert set(a)==set(b) and len(a)==104
    assert all(a[k]['generations'][0]['messages']==b[k]['generations'][0]['messages'] for k in a)
    fixes=[k[1] for k in a if k[0]=='eval' and not a[k]['correct'] and b[k]['correct']];regressions=[k[1] for k in a if k[0]=='eval' and a[k]['correct'] and not b[k]['correct']]
    preservation_losses=[list(k) for k in a if k[0]!='eval' and a[k]['correct'] is True and b[k]['correct'] is not True]
    ceiling=metrics['baseline']['fresh']>=31
    gates=dict(accuracy=metrics['trained']['fresh']>=29,categories=all(v['correct']>=7 for v in metrics['trained']['categories'].values()),gain=(metrics['trained']['fresh']>=metrics['baseline']['fresh'] if ceiling else len(fixes)-len(regressions)>=2),preservation=not preservation_losses,prose=review['no_material_degradation'])
    out=dict(status='completed',metrics=metrics,fixes=fixes,regressions=regressions,preservation_losses=preservation_losses,ceiling=ceiling,gates=gates,accepted=all(gates.values()),prose_review=review,training=json.loads((records/'tool-learning-training-pilot.json').read_text()),runs={k:v['run'] for k,v in arms.items()})
    atomic_json(records/'tool-learning-results.json',out)
    print(json.dumps({k:v for k,v in out.items() if k not in ('training','prose_review')},indent=2))
if __name__=='__main__':main()
