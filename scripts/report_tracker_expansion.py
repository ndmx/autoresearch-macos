"""Verify immutable evidence and report successes separately from failed gates."""
import json
from model_tools import ROOT
from run_support import atomic_json,file_digest
from native_final import extract_final
from tracker_service import parse_event

def main():
    def read(p):return json.loads(p.read_text())
    def load(name):
        rec=read(ROOT/'docs/records'/name);run=ROOT/'runs'/rec['run'];assert file_digest(run/'run.json')==rec['sha256'];return rec,run,read(run/'run.json')
    sr,sp,s=load('tracker-expansion-scale.json');ar,ap,a=load('tracker-expansion-acceptance.json');cr,cp,c=load('tracker-expansion-acceptance-completion.json')
    assert s['status']=='completed' and a['status']=='failed' and c['status']=='completed' and c['prior']==ar
    for meta,path,key in [(s,sp,'source_hashes'),(a,ap,'sources')]:
        for name,h in meta[key].items():assert file_digest(path/name)==h
    assert file_digest(cp/'finish_tracker_acceptance.py')==c['source_sha256']
    data=ROOT/'data/tracker-expansion-v1';manifest=read(data/'manifest.json');assert manifest['protocol_sha256']==file_digest(ROOT/'docs/TRACKER_EXPANSION_PROTOCOL.md')
    for n,h in manifest['files'].items():assert file_digest(data/n)==h
    scale={x['id']:x for x in read(data/'scale.json')};raw_count=0
    for x in s['outputs']:
        row=scale[x['id']];r=x['result'];assert len(x['generations'])==len(r['entries'])==len(row['events'])
        assert r['snapshot']==row['expected'] and x['correct']
        for gen,entry,event in zip(x['generations'],r['entries'],row['events']):
            final=extract_final(gen['text'],True);assert final==entry['text'];assert parse_event(final,row['task'])==event==entry['event'];raw_count+=1
    assert len(s['outputs'])==12 and {(x['id'],x['seed']) for x in s['outputs']}=={(id,seed) for id in scale for seed in (42,43)}
    acceptance={x['id']:x for x in read(data/'acceptance.json')};mem=list(s['memory'])+list(c['memory']);fresh=[]
    for meta,path in [(a,ap),(c,cp)]:
        for name,h in meta['artifacts'].items():
            f=path/name;assert file_digest(f)==h;r=read(f);mem+=r['memory'];row=acceptance[name.split('-full')[0] if '-full' in name else name.split('-paused')[0] if '-paused' in name else name.split('-resumed')[0] if '-resumed' in name else name.split('-replayed')[0]]
            assert [e['event'] for e in r['entries']]==row['events'][:len(r['entries'])]
            assert r['new_model_calls']==len(r['generations'])
            offset=r['reused_events']
            for i,g in enumerate(r['generations']):
                final=extract_final(g['text'],True);raw_count+=1
                if offset+i<len(r['entries']):assert final==r['entries'][offset+i]['text']
                else:assert final==r['rejected']
            if r['status']!='completed':assert 'answers' not in r
            else:
                assert r['snapshot']==row['expected']
                for ans in r['answers']:
                    e=ans['entity'];kind=ans['kind'];w=row['expected'];value=w['locations'][e] if kind=='location' else w['carried_by'].get(e)
                    status=('unknown' if value=='unknown' else 'known') if kind=='location' else ('held' if value else ('unheld' if e in w['loose_objects'] else 'unknown'))
                    assert ans['value']==value and ans['status']==status
                    for ref in ans['evidence']:assert ref['sentence']==row['task']['sentences'][ref['step']-1]
            if name.endswith('-full.json'):fresh.append(dict(id=row['id'],status=r['status'],processed=r['processed'],correct=r['status']=='completed',rejected=r.get('rejected')))
    retention={x['id']:x for x in read(cp/'retention.json')}
    assert len(c['retention'])==64 and file_digest(cp/'retention.json')==read(ROOT/'data/direct-events-v1/manifest.json')['files']['heldout.json']
    for x in c['retention']:
        g=x['generations'][0];raw_count+=1;assert parse_event(extract_final(g['text'],True),retention[x['id']]['entities'])==x['event']==retention[x['id']]['event'];assert x['correct']
    accepted=read(ROOT/'docs/records/direct-events-results.json');assert file_digest(ROOT/accepted['training']['adapter']/'adapters.safetensors')==accepted['training']['adapter_sha256']
    out=dict(status='completed',weights_changed=False,records=dict(scale=sr,acceptance=ar,completion=cr),scale=dict(correct=12,executions=12,distinct_stories=6,events=680,max_events=100,max_people=6,max_objects=8,rooms=5),fresh=fresh,resume=c['resume'],retention=dict(correct=64,total=64),raw_generations_verified=raw_count,tests=86,resources={key:max(x[key] for x in mem) for key in ['active_gib','live_plus_cache_gib','rss_gib','swap_growth_mib']},gates=dict(scale=True,fresh_stories=sum(x['correct'] for x in fresh)==4,retention=True,resume_equivalence=all(x['equivalent'] for x in c['resume']),resume_full_completion=all(x['completed'] for x in c['resume'])),decision='Do not promote expanded extraction reliability; retain prior narrow candidate and rejection-only safeguards.',limitation='Three fresh stories fail on the same full entity-copy error: front den becomes den. No failed event was applied. Acceptance harness stopped after correctly refused failed-journal replay; only unexecuted checks were subsequently completed.')
    f=ROOT/'docs/records/tracker-expansion-results.json';assert not f.exists();atomic_json(f,out);print(json.dumps(out,indent=2))
if __name__=='__main__':main()
