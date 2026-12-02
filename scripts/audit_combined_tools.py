"""Replay, prompt isolation, adapter identity and frozen-data audit; no inference."""
import json
from model_tools import ROOT
from run_support import file_digest,atomic_json
from tool_learning import BoundTools,initial_messages
from combined_tools import routing_messages,render_value
from run_combined_tools import score
from tracker_runtime import model_info

def main():
    data=ROOT/'data/combined-tools-v1';m=json.loads((data/'manifest.json').read_text());assert file_digest(ROOT/'docs/COMBINED_TOOLS_PROTOCOL.md')==m['protocol_sha256']
    for n,h in m['files'].items():assert file_digest(data/n)==h
    rows={r['id']:r for r in json.loads((data/'eval.json').read_text())};past=[]
    for n in ['train_cases','eval']:past+=json.loads((ROOT/f'data/tool-learning-v1/{n}.json').read_text())
    assert not {r['question'] for r in rows.values()}&{r['question'] for r in past}
    cases=generations=calls=rendered=0;arms={}
    for arm in ['baseline','trained','combined']:
        ref=json.loads((ROOT/f'docs/records/combined-tools-{arm}.json').read_text());run=ROOT/'runs'/ref['run'];assert ref['status']=='completed' and file_digest(run/'run.json')==ref['sha256'];meta=json.loads((run/'run.json').read_text());arms[arm]=meta
        for n,h in meta['sources'].items():assert file_digest(run/n)==h
        for x in meta['outputs']:
            cases+=1;generations+=len(x['generations'])
            if x['split']!='eval':
                assert all(g['adapter']==('trained' if arm=='trained' else 'baseline') for g in x['generations']);continue
            r=rows[x['id']];expected=routing_messages(r['question'],r.get('context')) if arm=='combined' else initial_messages(r['question'],r.get('context'))
            assert x['generations'][0]['messages']==expected
            assert all(x[k]==v for k,v in score(r,x).items())
            if arm=='combined':
                assert len(x['generations'])<=2 and len(x['trace'])<=1
                assert x['generations'][0]['adapter']=='baseline'
                if len(x['generations'])==2:assert x['generations'][1]['adapter']=='trained' and x['generations'][1]['messages']==initial_messages(r['question'],r.get('context'))
                routing=x.get('routing') or {};c=r['category'];expected_route=(routing.get('route')==c if c in ('calculator','history') else ('answer' in routing if c=='no_tool' else routing.get('clarify',{}).get('field')==r['expected']))
                assert x['route_correct']==expected_route
            else:assert all(g['adapter']==arm for g in x['generations'])
            tools=BoundTools(r.get('task'),ROOT/r['journal'] if r.get('journal') else None)
            for t in x['trace']:assert tools.dispatch(t['action'])==t['result'];calls+=1
            if x.get('source')=='host_rendered_tool_value':
                assert x['answer']==render_value(x['trace'][-1]['result']);rendered+=1
    baseline={(x['split'],x['id']):x for x in arms['baseline']['outputs']}
    trained={x['id']:x for x in arms['trained']['outputs'] if x['split']=='eval'}
    specialist_matches=0
    for x in arms['combined']['outputs']:
        if x['split']=='eval' and len(x['generations'])==2:
            assert x['generations'][1]==trained[x['id']]['generations'][0];specialist_matches+=1
    preserved=0
    for x in arms['combined']['outputs']:
        if x['split']!='eval':
            old=baseline[x['split'],x['id']];assert x['generations']==old['generations'];preserved+=1
    _,_,identity=model_info();rec=json.loads((ROOT/'docs/records/tool-learning-training-pilot.json').read_text());assert identity['adapter']==rec['parent_adapter_sha256'];assert file_digest(ROOT/rec['adapter']/'adapters.safetensors')==rec['adapter_sha256']
    correction=json.loads((ROOT/'docs/records/combined-tools-label-correction.json').read_text())
    corrected_path=ROOT/'docs/records/combined-tools-corrected-eval.json';assert file_digest(corrected_path)==correction['corrected_sha256'] and file_digest(data/'eval.json')==correction['original_sha256']
    corrected={r['id']:r for r in json.loads(corrected_path.read_text())};assert set(corrected)==set(rows)
    for k,r in corrected.items():
        original=dict(rows[k]);original['expected']=r['expected'];assert original==r
        if 'request' in r:
            tools=BoundTools(r.get('task'),ROOT/r['journal'] if r.get('journal') else None)
            assert render_value(tools.dispatch(r['request']))==r['expected']
    report=json.loads((ROOT/'docs/records/combined-tools-results.json').read_text())
    for arm,arm_meta in arms.items():assert sum(score(corrected[x['id']],x)['correct'] for x in arm_meta['outputs'] if x['split']=='eval')==report['metrics'][arm]['correct']
    rows=corrected
    pairs_changed=0
    for i in range(8):
        a,b=[r for r in rows.values() if r.get('pair')==i];assert a['context']==b['context'] and a['question']==b['question'];pairs_changed+=a['expected']!=b['expected']
    out=dict(status='passed',cases=cases,generations=generations,replayed_calls=calls,host_rendered_answers=rendered,legacy_outputs_identical=preserved,specialist_outputs_identical=specialist_matches,paired_worlds_with_different_answers=pairs_changed,total_pairs=8,dataset_files=len(m['files']),adapters_unchanged=True,corrected_labels_verified=len(correction['corrections']))
    atomic_json(ROOT/'docs/records/combined-tools-audit.json',out);print(json.dumps(out,indent=2))
if __name__=='__main__':main()
