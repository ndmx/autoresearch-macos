"""Build one-event supervision exclusively from the allowed training stories."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tracking_transition import build_rows,audit
from scripts.evaluate_mini_world import load_split
from run_support import file_digest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT/'data/carrier-orders-v1')
    p.add_argument('--output',type=Path,default=ROOT/'data/tracking-transitions-v1')
    a=p.parse_args();v=json.loads((a.source/'manifest.json').read_text())
    train=load_split(a.source,'train');dev=load_split(a.source,'dev')
    rows=build_rows(train,v);report=audit(train,dev,v)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'train.transitions.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
    manifest={'name':'tracking-transitions-v1','audit':report,'final_test_read':False,
              'files_sha256':{'train.transitions.jsonl':file_digest(a.output/'train.transitions.jsonl')},
              'source_sha256':{n:file_digest(a.source/n) for n in ('manifest.json','train.jsonl','dev.jsonl')},
              'code_sha256':{n:file_digest(ROOT/n) for n in ('tracking_transition.py','tracking_trace.py','scripts/build_tracking_transition_pack.py','lessons/mini_world.py')}}
    (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
