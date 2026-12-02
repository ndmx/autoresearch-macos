"""Sixteen frozen structured-event cases; both arms get the same story."""
import json
from pathlib import Path
from tracker_guided_writer import track,plan,execute,goal_met
ROOT=Path(__file__).resolve().parents[1]
def main():
 cases=[]
 for family,items in [('supply',['mango juice','cider']),('location',['music box','medal']),('ownership',['violin','thermos']),('tools',['chisel','whisk'])]:
  for i,item in enumerate(items):
   actor,other=[('Mina','Reed'),('Elsa','Joel')][i]
   for branch in [0,1]:
    s=dict(family=family,item=item,actor=actor,other=other);events=[]
    if family=='supply':
     s['amount']=1
     if branch==0:events=[dict(op='consume',amount=1)]
     story=f'A jug contains one cup of {item}. '+('A visitor drinks that last cup. ' if branch==0 else 'Nobody drinks from it. ')+f'{actor} wants to serve one cup to {other}. More {item} is available in the kitchen if needed.'
    elif family=='location':
     s.update(object_room='attic',bag_room='attic',inside_bag=bool(branch),rooms=['attic','porch']);events=[dict(op='move_bag',room='porch')]
     story=f'{actor} leaves a {item} '+('inside' if branch else 'beside')+f' a bag in the attic. {other} carries the bag to the porch. {actor} wants to collect the {item}.'
    elif family=='ownership':
     s.update(owner=other if branch else actor,holder=actor);events=[dict(op='finish_use',actor=actor)]
     story=f'{actor} is using a {item} that belongs to {s["owner"]}. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.'
    else:
     s['tools']=2
     if branch==0:events=[dict(op='remove_tool',amount=1)]
     story=f'There are two tools of the same kind on a table. '+('Someone takes one away. ' if branch==0 else 'Both remain on the table. ')+f'{actor} and {other} each need a {item} to begin work together. These tools are '+('chisels' if item=='chisel' else 'whisks')+'. They can fetch one more if needed.'
    case=dict(id=f'{family}-{i}-{branch}',family=family,branch=branch,initial=s,events=events,story=story)
    state=track(case);actions=plan(state);assert goal_met(execute(state,actions));case.update(verified_state=state,verified_plan=actions)
    cases.append(case)
 p=ROOT/'docs/records/tracker-writer-data.json';assert not p.exists();p.write_text(json.dumps(dict(cases=cases),indent=2)+'\n')
 (ROOT/'examples/tracker-writer-case.json').write_text(json.dumps(cases[0],indent=2)+'\n');print('Frozen16 cases; symbolic plans valid')
if __name__=='__main__':main()
