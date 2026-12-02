"""Export event trace targets from allowed training stories only; no new stories."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tracking_trace import truth,target_text,prompt_text
from scripts.evaluate_mini_world import load_split
from run_support import file_digest


def build_rows(rows,vocabulary):
    examples=[]
    for row in rows:
        if row['split']!='train':raise ValueError('Cannot export evaluation rows for training')
        state=truth(row,vocabulary)
        examples.append({'id':row['id'],'story_id':row['story_id'],'pair_id':row['pair_id'],
                         'split':'train','target_source':'simulator_event_state_table',
                         'verified_state':state,'messages':[{'role':'user','content':prompt_text(row)},
                                                           {'role':'assistant','content':target_text(state)}]})
    if len({e['id'] for e in examples})!=len(examples):raise ValueError('Duplicate trace row')
    return examples


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'data/carrier-orders-v1')
    parser.add_argument('--output',type=Path,default=ROOT/'data/tracking-traces-v1')
    args=parser.parse_args()
    vocabulary=json.loads((args.source/'manifest.json').read_text())
    rows=load_split(args.source,'train');dev=load_split(args.source,'dev')
    if {r['story_id'] for r in rows}&{r['story_id'] for r in dev}:raise ValueError('Story leakage')
    examples=build_rows(rows,vocabulary)
    args.output.mkdir(parents=True,exist_ok=False)
    for name,values in [('train.audit.jsonl',examples),('train.messages.jsonl',[{'messages':e['messages']} for e in examples])]:
        (args.output/name).write_text(''.join(json.dumps(e,sort_keys=True)+'\n' for e in values))
    manifest={'name':'tracking-traces-v1','examples':len(examples),'steps_per_story':5,
              'source_sha256':{n:file_digest(args.source/n) for n in ('manifest.json','train.jsonl','dev.jsonl')},
              'files_sha256':{n:file_digest(args.output/n) for n in ('train.audit.jsonl','train.messages.jsonl')},
              'code_sha256':{n:file_digest(ROOT/n) for n in ('tracking_trace.py','scripts/build_tracking_trace_pack.py','lessons/mini_world.py')},
              'final_test_read':False,'limitations':['Same full training stories, longer simulator targets',
                 'Two-person five-event carrier pilot; no new difficulty or gold trace injected at inference',
                 'Prefix states can repeat across stories; evaluation units remain whole held-out stories']}
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'examples':len(examples),'example':examples[0]},indent=2))


if __name__=='__main__':main()
