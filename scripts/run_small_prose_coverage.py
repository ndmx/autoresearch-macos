"""Run exactly one training/evaluation pipeline, stopping permanently on failure."""
import json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json

def main():
 record=ROOT/'docs/records/small-prose-coverage-pipeline.json'
 # Exclusive create prevents duplicate supervisors from starting this experiment.
 with record.open('x') as f:json.dump(dict(status='starting',pid=os.getpid()),f)
 started=time.time();meta=dict(status='running',pid=os.getpid(),started_unix=started,completed_phases=[])
 try:
  smoke=json.loads((ROOT/'docs/records/small-prose-coverage-smoke.json').read_text());assert smoke['status']=='completed'
  for phase,script,args,timeout in [('training','train_small_prose_coverage.py',['--phase','pilot'],3960),('evaluation','eval_small_prose_coverage.py',[],930),('scoring','report_small_prose_coverage.py',[],60)]:
   meta.update(phase=phase);atomic_json(record,meta);print('START',phase,flush=True)
   with (ROOT/'runs'/f'small-prose-coverage-{phase}.log').open('x') as log:
    subprocess.run([sys.executable,str(ROOT/'scripts'/script),*args],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=timeout)
   meta['completed_phases'].append(phase);print('DONE',phase,flush=True)
  meta.update(status='awaiting_story_review',seconds=time.time()-started)
 except BaseException as e:
  meta.update(status='failed',error=repr(e),seconds=time.time()-started);atomic_json(record,meta);raise
 atomic_json(record,meta);print('All automated work complete. Story review required; no subsequent training queued.',flush=True)
if __name__=='__main__':main()
