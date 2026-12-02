"""Replay saved tool calls and rescore records without model inference."""
import json
from model_tools import ROOT
from run_support import file_digest,atomic_json
from tool_learning import BoundTools,initial_messages
from run_tool_learning import score
from tracker_runtime import model_info

def main():
    data=ROOT/'data/tool-learning-v1';manifest=json.loads((data/'manifest.json').read_text())
    assert manifest['protocol_sha256']==file_digest(ROOT/'docs/TOOL_LEARNING_PROTOCOL.md')
    for n,h in manifest['files'].items():assert file_digest(data/n)==h
    rows={r['id']:r for r in json.loads((data/'eval.json').read_text())};calls=generations=cases=0
    for arm in ['baseline','trained']:
        ref=json.loads((ROOT/f'docs/records/tool-learning-{arm}.json').read_text());run=ROOT/'runs'/ref['run'];assert file_digest(run/'run.json')==ref['sha256'];meta=json.loads((run/'run.json').read_text())
        for n,h in meta['sources'].items():assert file_digest(run/n)==h
        for o in meta['outputs']:
            cases+=1;generations+=len(o['generations'])
            if o['split']!='eval':continue
            row=rows[o['id']];assert o['generations'][0]['messages']==initial_messages(row['question'],row.get('context'))
            assert all(o[k]==v for k,v in score(row,o).items())
            tools=BoundTools(row.get('task'),ROOT/row['journal'] if row.get('journal') else None)
            for t in o['trace']:assert tools.dispatch(t['action'])==t['result'];calls+=1
    train=json.loads((ROOT/'docs/records/tool-learning-training-pilot.json').read_text());assert train['base_before']==train['base_after'] and train['adapter_before']!=train['adapter_after']
    assert file_digest(ROOT/train['adapter']/'adapters.safetensors')==train['adapter_sha256']
    pack,parent,identity=model_info();assert identity['adapter']==train['parent_adapter_sha256']
    out=dict(status='passed',cases=cases,generations=generations,replayed_calls=calls,dataset_files=len(manifest['files']),parent_unchanged=True,training_base_unchanged=True,training_adapter_changed=True)
    atomic_json(ROOT/'docs/records/tool-learning-audit.json',out);print(json.dumps(out,indent=2))
if __name__=='__main__':main()
