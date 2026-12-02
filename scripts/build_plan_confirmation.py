"""Fresh frozen confirmation; no training changes or final-test access."""
import json,copy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest
from tracker_guided_writer import track,plan,sentence,validate_text
from build_plan_sft import prompt
from writer_prompts import system_prompt

def main():
 dst=ROOT/'docs/records/plan-confirmation-data.json';assert not dst.exists()
 source=ROOT/'docs/records/plan-sft-data.json';old=json.loads(source.read_text());evaluation=[]
 people=[('Amira','Dario'),('Leif','Tessa'),('Ines','Bruno'),('Yara','Milo')]
 items={'supply':['cherry juice','soy milk','black coffee','pineapple juice'],'location':['locket','ticket','shell','marble'],'ownership':['ukulele','telescope','backpack','sketchbook'],'tools':['ladle','chisel','hoe','paintbrush']}
 for family,objects in items.items():
  for i,item in enumerate(objects):
   a,b=people[i];pair=[]
   for branch in [0,1]:
    src=next(r['case'] for r in old['evaluation'] if r['id']==f'evaluation-{family}-0-{branch}');c=copy.deepcopy(src);s=c['initial'];s.update(actor=a,other=b,item=item)
    if family=='location':s.update(object_room='loft',bag_room='loft',rooms=['loft','courtyard']);c['events']=[dict(op='move_bag',room='courtyard')]
    elif family=='ownership':s.update(owner=b if branch else a,holder=a);c['events']=[dict(op='finish_use',actor=a)]
    c['id']=f'confirm-{family}-{i}-{branch}'
    if family=='supply':
     fact='A visitor has just drunk all of it, leaving nothing in the jug.' if branch==0 else 'It has not been touched; that cup is still in the jug.'
     c['story']=f'{a} promised {b} a cup of {item}. Earlier, the jug held exactly one cup. {fact} A fresh supply of {item} is nearby. Complete the serving task.' if i%2==0 else f'The next task for {a} is to give {b} one cup of {item}. Start with a jug that originally held one cup. '+('That cup was consumed, so the jug is empty. ' if branch==0 else 'That cup remains available. ')+f'More {item} can be obtained if needed.'
    elif family=='location':
     fact='packed inside the bag' if branch else 'left outside the bag, alongside it'
     c['story']=f'Only the bag travels: {b} carries it from the loft to the courtyard. Before the move, the {item} was {fact} in the loft. {a} now needs to collect the {item}.' if i%2==0 else f'{a} needs the {item}. It was {fact} when {b} took the bag from the loft to the courtyard. Nothing else was moved.'
    elif family=='ownership':
     owner=s['owner'];c['story']=f'{a} is holding the {item} after finishing the job. The owner is {owner}. Finish by having the owner store it. A user who is not the owner must hand it back first.' if i%2==0 else f'Work with the {item} has ended, and it is still in {a}\'s hands. It belongs to {owner}. Return it if necessary, then let its owner put it away.'
    else:
     fact='One of the original two has been taken away; only one remains.' if branch==0 else 'Both of the original two remain available.'
     c['story']=f'Work may begin only when {a} and {b} each hold a separate {item}. {fact} Obtain another {item} only if the current supply is insufficient.' if i%2==0 else f'{a} and {b} are about to work side by side. Each needs an individual {item}. '+('There is now just one on the table because somebody removed the other. ' if branch==0 else 'The table still has two. ')+f'An additional {item} is available elsewhere if necessary.'
    state=track(c);actions=plan(state);c.update(verified_state=state,verified_plan=actions);answer=' '.join(sentence(state,x) for x in actions);validate_text(state,answer)
    row=dict(id=c['id'],system=system_prompt(),prompt=prompt(c),answer=answer,kind='task',family=family,case=c,split_condition='fresh_changed_wording');evaluation.append(row);pair.append(row)
   for j in [0,1]:
    try:validate_text(track(pair[j]['case']),pair[1-j]['answer'])
    except ValueError:pass
    else:raise AssertionError('Counterfactual targets not distinguished')
 stories=[
 ('Alma tied a kite to its string. As she ran across the field, the string snagged on a low fence.','Resolve snag before free flight; preserve kite and string.'),
 ('Bastian carried a bowl of flour toward the table. He tripped, and the flour spilled onto the clean floor.','Respond coherently to spilled flour; do not silently put spilled flour back in bowl.'),
 ('Celia planned to mail a birthday card. At the postbox, she noticed she had not written the address on the envelope.','Address missing address before mailing; coherent continuation.'),
 ('Dorian was painting a blue door. Halfway through, his paintbrush fell into a patch of dirt.','Respond to dirty brush coherently; no unexplained clean brush.'),
 ('Elara set a picnic cloth under a tree. A sudden breeze lifted one corner and tipped an empty cup.','Plausible response to wind; cup is empty, do not invent spilled drink.'),
 ('Florian walked home with a loaf of bread in a paper bag. Rain began, and the bag started to soften.','Coherent protection or handling of bread/bag in rain.'),
 ('Greer found a small turtle on the garden path. A wheelbarrow was approaching along the same path.','Plausible response preserving turtle and avoiding unexplained collision/resolution.'),
 ('Hollis wanted to finish a puzzle before bedtime. One piece had slipped beneath the edge of the rug.','Retrieve or find missing piece coherently, then continue puzzle.')]
 retention=[dict(id=f'confirm-prose-{i}',system=system_prompt(),prompt=p,constraint=c,kind='retention') for i,(p,c) in enumerate(stories)]
 new={r['prompt'] for r in evaluation+retention};assert len(new)==40 and not new & {r['prompt'] for r in old['train']+old['evaluation']+old['retention']}
 dst.write_text(json.dumps(dict(evaluation=evaluation,retention=retention,source_sha256=file_digest(source),scope='Fresh exact stories; related rule families and supplied gold plans; not independent judge'),indent=2)+'\n');print('Frozen32 paired task cases plus8 prose; targets verified, no exact prompt overlap')
if __name__=='__main__':main()
