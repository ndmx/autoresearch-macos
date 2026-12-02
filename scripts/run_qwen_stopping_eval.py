"""Sequential evaluation, stopping on any failed resource guard."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--arm',choices=['parent','adapter'],required=True);ap.add_argument('--adapter',type=Path);args=ap.parse_args()
for split in (['development','retention'] if args.arm=='parent' else ['development','regression','retention']):
 command=[sys.executable,str(ROOT/'scripts/eval_qwen_stopping.py'),'--arm',args.arm,'--split',split]
 if args.adapter:command+=['--adapter',str(args.adapter)]
 subprocess.run(command,cwd=ROOT,check=True,timeout=1980)
