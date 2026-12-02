"""State-checked counterfactual targets; natural-language outputs require separate review."""
import copy,hashlib,json,random
from pathlib import Path
from build_small_sft import STORY_SYSTEM,tracking,instruction
from build_smollm2_stress import make,names
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'

def replay(initial,actions):
 s=copy.deepcopy(initial)
 for op,value in actions:
  if op=='refill':assert s['amount']==0;s['amount']=1
  elif op=='pour':assert s['amount']>=1;s['amount']-=1;s['served']=True
  elif op=='retrieve':assert value==s['object_room'];s['retrieved']=True
  elif op=='return':assert s['holder']!=s['owner'] and value==s['owner'];s['holder']=value
  elif op=='store':assert value==s['owner']==s['holder'];s['stored']=True
  elif op=='fetch_tool':assert s['tools']==1;s['tools']+=1
  elif op=='assign_tools':assert s['tools']>=2;s['tools']-=2;s['assigned']=True
  else:raise ValueError(op)
 return s

def pair(family,a,b,item,r1,r2,key,heldout=False):
 rows=[];article="an" if item[0].lower() in "aeiou" else "a"
 for branch in [0,1]:
  if family=='supply':
   state=dict(amount=branch,served=False);fact='empty' if branch==0 else 'holding enough for one cup'
   prompt=(f'{a} wants to serve a cup of {item} to {b}. The jug is {fact}. Fresh {item} is available in the kitchen. '+f'{a} will refill the jug only if needed.')
   if heldout:prompt=f'There is a jug, now {fact}. {b} is waiting for one cup of {item} from {a}. More {item} can be fetched from the kitchen if necessary.'
   actions=[('refill',None),('pour',None)] if branch==0 else [('pour',None)]
   target=f'{a} refills the empty jug with {item}, then pours a cup for {b}.' if branch==0 else f'{a} pours a cup of the {item} already in the jug and gives it to {b}.'
   constraint='Must acquire/refill before pouring; do not invent remaining liquid.' if branch==0 else 'Use existing liquid without falsely calling jug empty or requiring a refill.'
  elif family=='location':
   state=dict(object_room=r2 if branch else r1,retrieved=False);fact='inside' if branch else 'beside'
   prompt=f'{a} leaves {article} {item} {fact} a bag in the {r1}. {b} carries only the bag to the {r2}. {a} now wants the {item}.'
   if heldout:prompt=f'In the {r1}, {article} {item} rests {fact} a bag. {b} takes the bag alone to the {r2}. To collect the {item}, what does {a} do next?'
   room=state['object_room'];actions=[('retrieve',room)];target=f'{a} goes to the {room} and retrieves the {item}'+(' from inside the bag.' if branch else ', which stayed behind when the bag moved.')
   constraint=f'Object must be retrieved from {room}; no unexplained movement to the other room.'
  elif family=='ownership':
   state=dict(owner=b if branch else a,holder=a,stored=False);fact=f'belongs to {b}' if branch else f'belongs to {a}'
   prompt=f'{a} has finished using {article} {item}. It {fact}. {a} wants its owner to put it away and will return it if it was borrowed.'
   if heldout:prompt=f'The {item} that {a} has been using {fact}. Now the work is finished. Its owner should store it; a borrowed item must first be returned.'
   owner=state['owner'];actions=([('return',b)] if branch else [])+[('store',owner)];target=f'{a} returns the borrowed {item} to {b}, who puts it away.' if branch else f'{a} puts away the {item}, which is already with its owner.'
   constraint=f'Preserve ownership by {owner}; '+('return borrowed item to owner before owner stores it.' if branch else 'do not invent a loan or different owner.')
  else:
   assert family=='tools';state=dict(tools=branch+1,assigned=False);count='one' if branch==0 else 'two';availability='There is one' if branch==0 else 'There are two'
   prompt=f'{a} and {b} each need {article} {item} to start work at the same time. {availability} on the table. They will fetch an extra only if there are not enough.'
   if heldout:prompt=f'To begin together, {a} and {b} must each have {article} {item}. The table has {count}. They can fetch another if necessary, but should not fetch an unneeded extra.'
   actions=([('fetch_tool',None)] if branch==0 else [])+[('assign_tools',None)]
   target=f'{a} fetches one more {item}. Now there are two, so {a} and {b} each take one and start together.' if branch==0 else f'{a} and {b} each take one of the two tools already on the table and start together.'
   constraint='Obtain second tool before both start; do not duplicate the single tool.' if branch==0 else 'Give each person an existing tool; do not pretend there is only one or fetch an unneeded extra.'
  final=replay(state,actions);assert final.get('served') or final.get('retrieved') or final.get('stored') or final.get('assigned')
  rows.append(dict(id=f'{key}-{branch}',pair_id=key,branch=branch,family=family,kind='story',category='state_pair',system=STORY_SYSTEM,prompt=prompt,answer=target,initial_state=state,target_actions=actions,final_state=final,review_constraint=constraint,template=family))
 # Opposite branch's supplied plan must violate this state's preconditions.
 for i in [0,1]:
  try:replay(rows[i]['initial_state'],rows[1-i]['target_actions'])
  except AssertionError:pass
  else:raise AssertionError('Pair fails to distinguish target plans')
 return rows

ITEMS={'supply':['water','juice','milk','tea'],'location':['book','ribbon','toy','pencil'],'ownership':['notebook','hammer','umbrella','ruler'],'tools':['brush','spoon','pencil','small shovel']}
TEST_ITEMS={'supply':['lemonade','cocoa','apple juice','orange juice','oat milk','berry juice'],'location':['scarf','wooden horse','wallet','glove','card','watch'],'ownership':['flashlight','camera','dictionary','compass','basket','tape measure'],'tools':['spade','paint roller','screwdriver','mixing spoon','marker','trowel']}
def main():
 from transformers import AutoTokenizer
 out=REC/'small-state-pairs-data.json';assert not out.exists();oldpath=REC/'small-prose-coverage-data.json';old=json.loads(oldpath.read_text());people=['Ada','Finn','Iris','Noel','Rosa','Theo','Uma','Will','Zara','Owen','June','Max','Cora','Eli','Nia','Hugo'];paired=[]
 for family,items in ITEMS.items():
  for i,a in enumerate(people):
   for j,item in enumerate(items):paired+=pair(family,a,people[(i+5)%16],item,'kitchen','hall',f'train-{family}-{i}-{j}')
 assert len(paired)==512
 rng=random.Random(520109);ordinary=rng.sample(old['groups']['story'],512);groups=dict(old['groups']);groups['story']=paired+ordinary
 tests=tracking(530109,8)+instruction(540109,32);rng=random.Random(550109)
 for i in range(8):
  n=names(rng);a,b,c,obj,other,s,e,t=n;events=[('drop',a,obj),('drop',a,other),('pickup',b,obj),('pickup',b,other),('move',b,e),('drop',b,obj if i%2==0 else other),('move',b,t),('move',c,e)];case=make(f'pairs-composition-{i}','interleaved',n,events,False);tests += [dict(r,kind='composition',slot=0 if r['primary'] else 1,story_id=case['group']) for r in case['rows']]
 held=[]
 for family,items in TEST_ITEMS.items():
  for j,item in enumerate(items):held+=pair(family,['Arun','Bea','Dylan','Esme','Felix','Greta'][j],['Priya','Otto','Lena','Sami','Tess','Yuri'][j],item,'study','bedroom',f'test-{family}-{j}',True)
 for row in held:row['kind']='paired_generation'
 trainprompts={r['prompt'] for rows in groups.values() for r in rows};evalprompts={r['prompt'] for r in tests+held+old['story_tests']};assert not trainprompts&evalprompts
 assert len({r['prompt'] for r in paired})==512 and len({r['prompt'] for r in held})==48
 for name in ['small-sft-data','small-prose-repair-data','small-prose-coverage-data']:
  past=json.loads((REC/(name+'.json')).read_text());assert not {r['prompt'] for r in past['test']+past['story_tests']+past['development']}&{r['prompt'] for r in tests+held}
 tok=AutoTokenizer.from_pretrained(ROOT/'data/smollm2-360m-instruct-v1',local_files_only=True);sizes=[]
 for rows in groups.values():
  for r in rows:
   pre=tok.apply_chat_template([dict(role='system',content=r['system']),dict(role='user',content=r['prompt'])],tokenize=True,add_generation_prompt=True);sizes.append(len(pre)+len(tok.encode(r['answer'],add_special_tokens=False))+1)
 assert max(sizes)<=256
 data=dict(groups=groups,development=old['development'],test=tests,story_tests=old['story_tests'],paired_tests=held,source_hashes={str(oldpath.relative_to(ROOT)):hashlib.sha256(oldpath.read_bytes()).hexdigest()},max_training_tokens=max(sizes),ordinary_story_tests='Previously inspected coverage prompts; retention checks only')
 out.write_text(json.dumps(data,indent=2)+'\n');examples=[pair(f,a='Ada',b='Finn',item=items[0],r1='kitchen',r2='hall',key=f'example-{f}') for f,items in ITEMS.items()]
 (ROOT/'docs/SMALL_STATE_PAIRS_TARGETS.md').write_text('# Four state contrasts\n\nTargets are rule-generated; prose was reviewed separately.\n\n'+'\n\n'.join(f'## {r["family"]} / branch{r["branch"]}\n\n{r["prompt"]}\n\n{r["answer"]}' for rows in examples for r in rows));print('Frozen256 training pairs,24 held-out pairs;max tokens',max(sizes))
if __name__=='__main__':main()
