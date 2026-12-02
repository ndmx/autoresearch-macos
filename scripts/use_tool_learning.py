"""Opt-in tool loop. The trained branch remains experimental unless accepted."""
import argparse,json
from pathlib import Path
from tool_learning import BoundTools,run_loop
from tool_learning_runtime import ToolExtractor
from tracker_history import load_prefix

def main():
    p=argparse.ArgumentParser();p.add_argument('question');p.add_argument('--arm',choices=['baseline','trained'],default='baseline');p.add_argument('--task',type=Path);p.add_argument('--journal',type=Path);a=p.parse_args()
    if bool(a.task)!=bool(a.journal):p.error('--task and --journal must be supplied together')
    task=context=None
    if a.task:
        task,entries=load_prefix(json.loads(a.task.read_text()),a.journal)
        context={k:task[k] for k in ('people','rooms','objects')};context['committed_steps']=len(entries)
    engine=ToolExtractor(a.arm);result=run_loop(a.question,context,engine,BoundTools(task,a.journal))
    print(json.dumps(dict(result=result,model=engine.identity,tokens=engine.tokens,memory=engine.memory[-1]),indent=2))
if __name__=='__main__':main()
