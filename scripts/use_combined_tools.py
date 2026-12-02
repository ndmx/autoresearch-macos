"""Opt-in combined adapter runtime; no changes to the original tracker CLI."""
import argparse,json
from pathlib import Path
from tracker_history import load_prefix
from tool_learning import BoundTools
from combined_tools import run_combined
from combined_runtime import SwitchingExtractor

def main():
    p=argparse.ArgumentParser();p.add_argument('question');p.add_argument('--task',type=Path);p.add_argument('--journal',type=Path);a=p.parse_args()
    if bool(a.task)!=bool(a.journal):p.error('--task and --journal must be supplied together')
    task=context=None
    if a.task:
        task,entries=load_prefix(json.loads(a.task.read_text()),a.journal);context={k:task[k] for k in ('people','rooms','objects')};context['committed_steps']=len(entries)
    engine=SwitchingExtractor()
    out=run_combined(a.question,context,lambda msgs:engine.generate('baseline',msgs),lambda msgs:engine.generate('trained',msgs),BoundTools(task,a.journal))
    print(json.dumps(dict(result=out,adapters=engine.identities,switches=engine.switches,tokens=engine.tokens,memory=engine.memory[-1]),indent=2))
if __name__=='__main__':main()
