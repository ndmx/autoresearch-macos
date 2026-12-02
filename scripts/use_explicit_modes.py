"""Explicit caller modes; no automated router and no training."""
import argparse,json
from pathlib import Path
from combined_runtime import SwitchingExtractor
from tracker_history import load_prefix
from explicit_modes import validate_request,run_explicit
from tool_learning import BoundTools

def main():
    p=argparse.ArgumentParser();p.add_argument('prompt');p.add_argument('--mode',choices=['ordinary','tool'],required=True);p.add_argument('--tool',choices=['calculator','history']);p.add_argument('--task',type=Path);p.add_argument('--journal',type=Path);a=p.parse_args()
    req=dict(mode=a.mode,prompt=a.prompt)
    if a.tool:req['tool']=a.tool
    try:validate_request(req)
    except ValueError as exc:p.error(str(exc))
    if bool(a.task)!=bool(a.journal):p.error('--task and --journal are required together')
    if a.tool=='history' and not a.task:p.error('History mode requires --task and --journal')
    if a.task and a.tool!='history':p.error('Task/journal apply only to history requests')
    task=context=None
    if a.task:
        task,entries=load_prefix(json.loads(a.task.read_text()),a.journal);context={k:task[k] for k in ('people','rooms','objects')};context['committed_steps']=len(entries)
    engine=SwitchingExtractor()
    result=run_explicit(req,context,lambda msgs:engine.generate('baseline',msgs),lambda msgs:engine.generate('trained',msgs),BoundTools(task,a.journal))
    print(json.dumps(dict(request=req,result=result,adapters=engine.identities,switches=engine.switches,tokens=engine.tokens,memory=engine.memory[-1]),indent=2))
if __name__=='__main__':main()
