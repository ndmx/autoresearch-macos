"""Explicit independent experimental variants; original tracker CLI stays unchanged."""
import argparse,json,os,sys
from pathlib import Path
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
from model_tools import ROOT,require
from tracker_service import strict_json,validate_task
from tracker_journal import run_journal
from tracker_runtime import model_info
from independent_runtime import IndependentExtractor
from run_support import atomic_json,file_digest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task',type=Path);parser.add_argument('--journal',type=Path)
    parser.add_argument('--output',type=Path);parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--arm',choices=['baseline','constrained','copy'],required=True)
    parser.add_argument('--pause-after',type=int);parser.add_argument('--check',action='store_true')
    args=parser.parse_args();engine=None;consumed=0
    try:
        require(args.task.stat().st_size<=131072,'Task file too large')
        task=validate_task(strict_json(args.task.read_text()))
        if args.check:
            print(json.dumps(dict(status='valid_input',sentences=len(task['sentences']),model_loaded=False)));return 0
        require(args.journal is not None,'--journal is required')
        require(0<=args.seed<2**32,'Seed must be an unsigned32-bit integer')
        if args.output:require(not args.output.exists(),'Output exists; choose a new output file')
        _,_,model=model_info()
        if args.arm=='copy':
            training=json.loads((ROOT/'docs/records/copying-training-pilot.json').read_text());require(training['status']=='completed','Copy adapter not ready')
            path=ROOT/training['adapter']/'adapters.safetensors';require(file_digest(path)==training['adapter_sha256'],'Copy adapter hash mismatch');model['adapter']=training['adapter_sha256']
        identity=dict(variant=args.arm,model=model,seed=args.seed,sampling=dict(thinking=True,temperature=.6,top_p=.95,top_k=20,response_tokens=4096,story_tokens=40960,context_tokens=8192),sources={n:file_digest(ROOT/'scripts'/n) for n in ['tracker_service.py','tracker_journal.py','tracker_runtime.py','direct_events.py','native_final.py','independent_runtime.py','entity_constraints.py']},world=file_digest(ROOT/'lessons/mini_world.py'))
        def restore(tokens):
            nonlocal consumed
            consumed=tokens
        def usage():return engine.tokens if engine else consumed
        def generate(messages):
            nonlocal engine
            if engine is None:
                engine=IndependentExtractor(args.arm);engine.reset(args.seed);engine.tokens=consumed
            return engine(messages)
        result=run_journal(task,generate,args.journal,identity,pause_after=args.pause_after,token_usage=usage,restore_usage=restore)
        result.update(experimental_variant=args.arm,model_loaded=engine is not None,tokens_consumed=usage(),identity=identity,memory=engine.memory if engine else [],generations=engine.generations if engine else [])
        if args.output:
            atomic_json(args.output,result);print(json.dumps({k:result[k] for k in ['status','processed','reused_events','new_model_calls','model_loaded']}|dict(output=str(args.output))))
        else:print(json.dumps(result,indent=2))
        return 0 if result['status'] in ('completed','paused') else 2
    except Exception as exc:
        print(json.dumps(dict(status='error',error=str(exc),model_loaded=engine is not None)),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
