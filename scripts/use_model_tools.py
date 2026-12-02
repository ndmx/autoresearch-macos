"""JSON-lines tool CLI, plus separate operator review/export commands."""
import argparse,json,sys
from pathlib import Path
from model_tools import Toolbox,CATALOG,ROOT

def main():
    p=argparse.ArgumentParser();p.add_argument('--db',type=Path,default=ROOT/'runs/model-tools/state.sqlite3');p.add_argument('--session',default='default');p.add_argument('--split',choices=['train','development','test','confirmation'],default='development');p.add_argument('--suite',default='interactive')
    group=p.add_mutually_exclusive_group();group.add_argument('--catalog',action='store_true');group.add_argument('--review',type=Path,help='Operator JSON: id,corrected,note');group.add_argument('--export',type=Path,help='Operator-only reviewed train candidates; refuses overwrite');args=p.parse_args()
    if args.catalog:print(json.dumps(CATALOG,indent=2));return
    box=Toolbox(args.db,args.session,args.split,args.suite)
    try:
        if args.review:
            r=json.loads(args.review.read_text());box.review_failure(r['id'],r['corrected'],r['note']);print('{"reviewed":true}')
        elif args.export:
            with args.export.open('x') as out:
                for r in box.export_candidates():out.write(json.dumps(r)+'\n')
        else:
            for line in sys.stdin:
                try:
                    if len(line)>65536:raise ValueError('Request too large')
                    result=box.dispatch(json.loads(line))
                except (ValueError,TypeError) as e:result=dict(ok=False,source='tool_error',error=str(e))
                print(json.dumps(result,allow_nan=False),flush=True)
    finally:box.close()
if __name__=='__main__':main()
