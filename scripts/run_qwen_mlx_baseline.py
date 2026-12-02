"""One resource-recovery comparison, no training or automatic retries."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
r=json.loads((ROOT/'docs/records/qwen-mlx-smoke-thinking.json').read_text());assert r['status']=='completed'
ap=argparse.ArgumentParser();ap.add_argument('--tag',default='baseline');ap.add_argument('--max-tokens',type=int,default=1536);args=ap.parse_args()
for mode in ['direct','thinking']:
 subprocess.run([sys.executable,str(ROOT/'scripts/eval_qwen_mlx.py'),'--mode',mode,'--limit','24','--tag',args.tag,'--max-tokens',str(args.max_tokens)],cwd=ROOT,check=True,timeout=1980)
print('MLX BASELINE COMPLETED',flush=True)
