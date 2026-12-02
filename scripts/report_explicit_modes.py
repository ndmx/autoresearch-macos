"""Fresh caller-assisted comparison; never confuse mode selection with learning."""
import json
from model_tools import ROOT
from run_support import atomic_json,file_digest

def main():
    records=ROOT/'docs/records';arms={};hashes={}
    for arm in ['baseline','trained','explicit']:
        ref=json.loads((records/f'explicit-modes-{arm}.json').read_text());p=ROOT/'runs'/ref['run']/'run.json';assert ref['status']=='completed' and file_digest(p)==ref['sha256'];arms[arm]=json.loads(p.read_text());hashes[arm]=ref['sha256']
    review=json.loads((records/'explicit-modes-review.json').read_text());assert review['run_hashes']==hashes
    metrics={};by={}
    for arm,m in arms.items():
        by[arm]={(x['split'],x['id']):x for x in m['outputs']};assert len(by[arm])==112
        fresh=[x for x in m['outputs'] if x['split']=='eval']
        metrics[arm]=dict(correct=sum(x['correct'] for x in fresh),complete_correct=sum(x['correct'] for x in fresh if x['category']!='clarify'),categories={c:dict(correct=sum(x['correct'] for x in fresh if x['category']==c),total=sum(x['category']==c for x in fresh)) for c in ['calculator','history','no_tool','clarify']},first_request_exact=sum(x.get('first_request_exact') is True for x in fresh),unnecessary_calls=sum(x.get('unnecessary_calls',0) for x in fresh),tool_errors=sum(x.get('tool_errors',0) for x in fresh),host_clarifications=sum(x.get('source')=='host_schema_clarification' for x in fresh),retention=sum(x['correct'] for x in m['outputs'] if x['split']=='retention'),objective=sum(x['correct'] is True for x in m['outputs'] if x['split']=='regression'),fresh_tokens=sum(x['tokens'] for x in fresh),fresh_seconds=sum(x['seconds'] for x in fresh),seconds=m['seconds'],peak_gib=max(x['active_gib'] for x in m['memory']),rss_gib=max(x['rss_gib'] for x in m['memory']),swap_growth_mib=max(x['swap_growth_mib'] for x in m['memory']))
    stronger=max(['baseline','trained'],key=lambda a:metrics[a]['correct']);explicit=metrics['explicit'];ceil=metrics[stronger]['correct']>=39
    fixes=[k[1] for k in by[stronger] if k[0]=='eval' and not by[stronger][k]['correct'] and by['explicit'][k]['correct']]
    losses=[k[1] for k in by[stronger] if k[0]=='eval' and by[stronger][k]['correct'] and not by['explicit'][k]['correct']]
    preservation=[list(k) for k,x in by['baseline'].items() if k[0]!='eval' and x['correct'] is True and by['explicit'][k]['correct'] is not True]
    gates=dict(total=explicit['correct']>=36,complete=explicit['complete_correct']>=30,ambiguity=explicit['categories']['clarify']['correct']>=6,gain=explicit['correct']>=metrics[stronger]['correct'] if ceil else len(fixes)-len(losses)>=2,preservation=not preservation,prose=review['explicit_no_material_degradation'],clarification_review=review['successful_clarifications_valid'])
    out=dict(status='completed',metrics=metrics,stronger_individual=stronger,ceiling=ceil,fixes=fixes,regressions=losses,preservation_losses=preservation,gates=gates,accepted=all(gates.values()),runs={k:v['run'] for k,v in arms.items()},review=review,interpretation='Caller supplies mode/tool. Host exact rendering and schema clarification are code behavior, not newly learned abilities.')
    atomic_json(records/'explicit-modes-results.json',out);print(json.dumps({k:v for k,v in out.items() if k!='review'},indent=2))
if __name__=='__main__':main()
