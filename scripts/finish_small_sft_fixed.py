"""Bounded completion monitor for the already-running training job."""
import json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];record=ROOT/'docs/records/small-sft-fp32-pilot.json';deadline=time.monotonic()+3000
while not record.exists():
 if time.monotonic()>deadline:raise TimeoutError('Training did not publish a result within50 minutes')
 time.sleep(15)
result=json.loads(record.read_text());assert result['status']=='completed',result.get('error')
print('Training complete; evaluating selected checkpoint',result['selected_step'],flush=True)
subprocess.run([sys.executable,str(ROOT/'scripts/eval_small_sft_fixed.py')],cwd=ROOT,check=True,timeout=2700)
subprocess.run([sys.executable,str(ROOT/'scripts/report_small_sft_fixed.py')],cwd=ROOT,check=True,timeout=60)
print('Automatic evaluation/scoring complete; human-style story review remains pending.',flush=True)
