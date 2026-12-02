"""Run the predeclared baseline arms serially; stop on any failed guard."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
smoke=json.loads((ROOT/'docs/records/qwen-smoke-thinking.json').read_text())
assert smoke['status']=='completed'
for mode,limit,tag,seconds in [('direct',2,'smoke',1800),('direct',24,'baseline',3600),('thinking',24,'baseline',3600)]:
 print('START',tag,mode,flush=True)
 subprocess.run([sys.executable,str(ROOT/'scripts/eval_qwen_reasoning.py'),'--mode',mode,'--limit',str(limit),'--tag',tag,'--seconds',str(seconds)],cwd=ROOT,check=True,timeout=seconds+180)
print('ALL BASELINE ARMS COMPLETED',flush=True)
