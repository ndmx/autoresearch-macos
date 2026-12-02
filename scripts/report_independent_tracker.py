"""Audit paired independent arms and the predeclared gates."""
import json
from model_tools import ROOT
from run_support import atomic_json,file_digest
from tracker_service import parse_event
from native_final import extract_final

def main():
    def read(p):return json.loads(p.read_text())
    data=ROOT/'data/independent-tracker-v1';manifest=read(data/'manifest.json');assert file_digest(ROOT/'docs/INDEPENDENT_TRACKER_PROTOCOL.md')==manifest['protocol_sha256']
    for f,h in manifest['files'].items():assert file_digest(data/f)==h
    arms={};records={};memory=[];raw_count=0
    for arm,suffix in [('baseline',''),('constrained','-compatibility'),('copy','')]:
        rec=read(ROOT/f'docs/records/independent-tracker-{arm}{suffix}.json');p=ROOT/'runs'/rec['run'];assert file_digest(p/'run.json')==rec['sha256'];r=read(p/'run.json');assert r['status']=='completed'
        for f,h in r['sources'].items():assert file_digest(p/f)==h
        assert r['data_hashes']==manifest['files'];arms[arm]=r;records[arm]=rec;memory+=r['memory']
        for split in ['fresh','retention','stories','regression']:
            rows=read(data/(split+'.json'));outputs=[x for x in r['outputs'] if x['split']==split];assert [x['id'] for x in outputs]==[x['id'] for x in rows]
            for row,x in zip(rows,outputs):
                raw_count+=len(x['generations'])
                if split in ('fresh','retention'):
                    final=extract_final(x['generations'][0]['text'],True);assert final==x['text']
                    try:event=parse_event(final,row['entities'])
                    except (ValueError,TypeError,KeyError):event=None
                    assert x['correct']==(event==row['event'])
                    if event is not None:assert x['event']==event
                elif split=='stories':
                    entries=x['entries'];events=[e['event'] for e in entries];assert events==row['events'][:len(events)]
                    assert x['correct']==(x['status']=='completed' and events==row['events'] and x['snapshot']==row['expected'])
                    for entry,gen in zip(entries,x['generations']):assert entry['text']==extract_final(gen['text'],True)
                elif 'expected' in row:assert x['correct']==(extract_final(x['generations'][0]['text'],True).strip()==row['expected'])
    summary={};comparisons={};by={a:{(x['split'],x['id']):x for x in r['outputs']} for a,r in arms.items()}
    for arm,r in arms.items():
        summary[arm]={split:dict(correct=sum(x.get('correct') is True for x in r['outputs'] if x['split']==split),total=sum(x['split']==split and x.get('correct') is not None for x in r['outputs']),schema_valid=sum(x['status']=='completed' for x in r['outputs'] if x['split']==split)) for split in ['fresh','retention','stories','regression']}
        summary[arm].update(seconds=r['seconds'],tokens=sum(x['tokens'] for x in r['outputs']))
    review=read(ROOT/'docs/records/independent-tracker-prose-review.json')
    for arm in arms:assert review['run_hashes'][arm]==records[arm]['sha256']
    for arm in ['constrained','copy']:
        paired={}
        for split in ['fresh','retention','regression']:
            fixes=[];regressions=[]
            for key,a in by['baseline'].items():
                if key[0]!=split:continue
                b=by[arm][key]
                if a.get('correct') is False and b.get('correct') is True:fixes.append(key[1])
                if a.get('correct') is True and b.get('correct') is False:regressions.append(key[1])
            paired[split]=dict(fixes=fixes,regressions=regressions,net_fixes=len(fixes)-len(regressions))
        f=paired['fresh'];gates=dict(fresh_accuracy=summary[arm]['fresh']['correct']>=94,net_gain=f['net_fixes']>=2,fresh_regressions=len(f['regressions'])<=1,retention=not paired['retention']['regressions'],stories=summary[arm]['stories']['correct']==4,objective=not paired['regression']['regressions'],prose=review[arm]['no_obvious_degradation'])
        comparisons[arm]=dict(paired=paired,gates=gates,promote=all(gates.values()))
    reasoning_equal=0;reasoning_total=0;constrained_calls=0
    for key,a in by['baseline'].items():
        b=by['constrained'][key]
        for ga,gb in zip(a['generations'],b['generations']):
            assert ga['messages']==gb['messages'];reasoning_total+=1
            reasoning_equal+=ga['text'].split('</think>')[0]==gb['text'].split('</think>')[0]
        if key[0]!='regression':
            for gen in b['generations']:assert gen['constrained_steps']>0;constrained_calls+=1
    train=read(ROOT/'docs/records/copying-training-pilot.json');assert train['status']=='completed' and train['base_before']==train['base_after'] and train['adapter_before']!=train['adapter_after'];assert train['data_sha256']==manifest['files']['train.json']
    assert file_digest(ROOT/train['adapter']/'adapters.safetensors')==train['adapter_sha256']==arms['copy']['model']['adapter']
    assert arms['baseline']['model']==arms['constrained']['model'];assert train['parent_adapter_sha256']==arms['baseline']['model']['adapter']
    failed=read(ROOT/'docs/records/independent-tracker-constrained.json');fr=ROOT/'runs'/failed['run']/'run.json';assert file_digest(fr)==failed['sha256'];assert read(fr)['status']=='failed' and not read(fr)['outputs']
    result=dict(status='completed',records=records,preserved_implementation_failure=failed,summary=summary,comparisons=comparisons,raw_generations_verified=raw_count,constrained_calls=constrained_calls,matched_reasoning_prefixes=dict(equal=reasoning_equal,total=reasoning_total),training=dict(run=train['run'],updates=train['updates'],examples=train['examples'],seconds=train['seconds'],adapter=train['adapter'],adapter_sha256=train['adapter_sha256'],base_unchanged=True,adapter_changed=True,peak_gib=max(x['peak_active_gib'] for x in train['memory'])),resources={k:max(x[k] for x in memory) for k in ['active_gib','rss_gib','swap_growth_mib']},history_demo=read(ROOT/'docs/records/tracker-history-demo.json'),limitation='One baseline fresh error leaves at most one net fix; the predeclared two-net-fix gain gate is unachievable on this frozen suite. No post-hoc test replacement.')
    out=ROOT/'docs/records/independent-tracker-results.json';assert not out.exists();atomic_json(out,result);print(json.dumps(result['summary'],indent=2));print(json.dumps(comparisons,indent=2))
if __name__=='__main__':main()
