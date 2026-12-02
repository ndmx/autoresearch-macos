"""Query a validated journal without loading a model or writing files."""
import argparse,json,sys
from pathlib import Path
from tracker_history import query_history
from tracker_service import strict_json

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('task',type=Path);p.add_argument('--journal',required=True,type=Path);p.add_argument('--query',required=True);a=p.parse_args()
    try:
        if a.task.stat().st_size>131072:raise ValueError('Task too large')
        print(json.dumps(query_history(strict_json(a.task.read_text()),a.journal,strict_json(a.query)),indent=2));return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:print(json.dumps(dict(status='error',error=str(exc))),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
