"""No-inference replay of prompts, tools, gold answers, scores and adapter identity."""
import json
from model_tools import ROOT
from run_support import file_digest,atomic_json
from tool_learning import BoundTools,initial_messages
from explicit_modes import validate_request,missing_field,QUESTIONS
from combined_tools import render_value
from explicit_modes_data import independent_history
from run_explicit_modes import score
from tracker_runtime import model_info

def main():
    data=ROOT/'data/explicit-modes-v1';manifest=json.loads((data/'manifest.json').read_text());assert file_digest(ROOT/'docs/EXPLICIT_MODES_PROTOCOL.md')==manifest['protocol_sha256']
    for n,h in manifest['files'].items():assert file_digest(data/n)==h
    rows={r['id']:r for r in json.loads((data/'eval.json').read_text())}
    for path in ['data/tool-learning-v1/train_cases.json','data/tool-learning-v1/eval.json','data/combined-tools-v1/eval.json']:
        assert not {r['question'] for r in rows.values()}&{r['question'] for r in json.loads((ROOT/path).read_text())}
    for r in rows.values():
        validate_request(r['request_input']);assert r['request_input']['prompt']==r['question']
        if r['category']=='history':
            assert r['expected']==independent_history(r['task'],r['request']['arguments'])
            assert render_value(BoundTools(r['task'],ROOT/r['journal']).dispatch(r['request']))==r['expected']
    cases=generations=calls=rendered=host_clarify=0;arms={}
    for arm in ['baseline','trained','explicit']:
        ref=json.loads((ROOT/f'docs/records/explicit-modes-{arm}.json').read_text());run=ROOT/'runs'/ref['run'];assert ref['status']=='completed' and file_digest(run/'run.json')==ref['sha256'];meta=json.loads((run/'run.json').read_text());arms[arm]=meta
        for n,h in meta['sources'].items():assert file_digest(run/n)==h
        for x in meta['outputs']:
            cases+=1;generations+=len(x['generations'])
            if x['split']!='eval':
                assert all(g['adapter']==('trained' if arm=='trained' else 'baseline') for g in x['generations']);continue
            r=rows[x['id']];ordinary=arm=='explicit' and r['request_input']['mode']=='ordinary'
            expected=[dict(role='user',content=r['question'])] if ordinary else initial_messages(r['question'],r.get('context'))
            assert x['generations'][0]['messages']==expected
            assert all(x[k]==v for k,v in score(r,x).items())
            expected_arm=('baseline' if ordinary else 'trained') if arm=='explicit' else arm
            assert all(g['adapter']==expected_arm for g in x['generations'])
            if arm=='explicit':assert len(x['generations'])==1 and len(x['trace'])<=1
            tools=BoundTools(r.get('task'),ROOT/r['journal'] if r.get('journal') else None)
            for t in x['trace']:assert tools.dispatch(t['action'])==t['result'];calls+=1
            if x.get('source')=='host_rendered_tool_value':assert x['answer']==render_value(x['trace'][-1]['result']);rendered+=1
            if x.get('source')=='host_schema_clarification':
                field=missing_field(x['proposed']);assert x['clarify']==dict(field=field,question=QUESTIONS[field]) and not x['trace'];host_clarify+=1
    baseline={(x['split'],x['id']):x for x in arms['baseline']['outputs']};trained={x['id']:x for x in arms['trained']['outputs'] if x['split']=='eval'};preserved=matched=0
    for x in arms['explicit']['outputs']:
        if x['split']!='eval':assert x['generations']==baseline[x['split'],x['id']]['generations'];preserved+=1
        elif rows[x['id']]['request_input']['mode']=='tool':assert x['generations'][0]==trained[x['id']]['generations'][0];matched+=1
    _,_,identity=model_info();rec=json.loads((ROOT/'docs/records/tool-learning-training-pilot.json').read_text());assert identity['adapter']==rec['parent_adapter_sha256'];assert file_digest(ROOT/rec['adapter']/'adapters.safetensors')==rec['adapter_sha256']
    report=json.loads((ROOT/'docs/records/explicit-modes-results.json').read_text())
    for arm,meta in arms.items():assert sum(x['correct'] for x in meta['outputs'] if x['split']=='eval')==report['metrics'][arm]['correct']
    out=dict(status='passed',cases=cases,generations=generations,replayed_calls=calls,host_rendered_answers=rendered,host_clarifications=host_clarify,legacy_outputs_identical=preserved,specialist_outputs_identical=matched,gold_history_answers_independently_checked=16,dataset_files=len(manifest['files']),adapters_unchanged=True)
    atomic_json(ROOT/'docs/records/explicit-modes-audit.json',out);print(json.dumps(out,indent=2))
if __name__=='__main__':main()
