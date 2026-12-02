"""Controlled order, length and two-object probes with independent text replay."""
import json,random,sys,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from check_smollm2_tracking_cases import check
SYSTEM='Follow the user instruction using only the stated story facts. Do not repeat the story.'
def make(group,condition,names,events,primary_only=True):
 a,b,c,obj,other,start,end,third=names;loc={x:start for x in [a,b,c]};hold={obj:a,other:a};ground={};text=[]
 for action,actor,target in events:
  if action=='move':loc[actor]=target;s=f'{actor} walks to the {target}.'
  elif action=='give':
   item,recipient=target;assert hold[item]==actor and loc[actor]==loc[recipient];hold[item]=recipient;s=f'{actor} hands the {item} to {recipient}.'
  elif action=='drop':
   assert hold[target]==actor;hold[target]=None;ground[target]=loc[actor];s=f'{actor} puts the {target} down in the {loc[actor]}.'
  elif action=='pickup':
   assert hold[target] is None and ground[target]==loc[actor];hold[target]=actor;s=f'{actor} picks up the {target}.'
  else:raise AssertionError(action)
  text.append(s)
 story=f'{a}, {b}, and {c} are in the {start}. {a} is carrying the {obj} and the {other}. '+' '.join(text)
 rows=[]
 for item in ([obj] if primary_only else [obj,other]):
  owner=hold[item];room=loc[owner] if owner else ground[item]
  case=dict(id=f'{group}-{condition}-{item}',pair=group,category=condition,entity_group='shared',story=story,object=item,expected_location=room,expected_holder=owner or 'nobody',people=[a,b,c],rooms=[start,end,third]);check(case)
  for task,q,answer,choices in [('location',f'Where is the {item} now? Reply with only the room name.',room,[start,end,third]),('holder',f"Who is carrying the {item} now? Reply with only the person's name, or nobody.",owner or 'nobody',[a,b,c,'nobody'])]:
   rows.append(dict(case_id=case['id'],pair=group,task=task,category=condition,entity_group='shared',system=SYSTEM,prompt=story+'\n'+q,answer=answer,choices=choices,condition=condition,group=group,object=item,primary=item==obj,event_count=len(events)))
 return dict(group=group,condition=condition,story=story,events=events,rows=rows,final_state=dict(people=loc,holders=hold,ground=ground))
def names(rng):
 a,b,c=rng.sample(['Maya','Leo','Nora','Sam','Ava','Ben'],3);obj,other=rng.sample(['key','book','ball','cup','coin','hat'],2);s,e,t=rng.sample(['kitchen','garden','hall','office','bedroom','bathroom'],3);return a,b,c,obj,other,s,e,t

def main():
 out=ROOT/'docs/records/smollm2-stress-data.json';assert not out.exists()
 rng=random.Random(77103);stages={'order':[],'length':[],'objects':[]}
 for i in range(8):
  n=names(rng);a,b,c,obj,other,s,e,t=n;give=('give',a,(obj,b));move=('move',b,e);decoy=('move',c,t)
  if i%2==0:baseline=[give,move,('drop',b,obj),decoy];reordered=[decoy,give,move,('drop',b,obj)]
  else:baseline=[give,move,decoy,('move',a,t)];reordered=[decoy,give,('move',a,t),move]
  x=make(f'order{i}','baseline',n,baseline);y=make(f'order{i}','reordered',n,reordered)
  assert x['final_state']==y['final_state'];assert sorted(map(str,x['events']))==sorted(map(str,y['events']))
  stages['order'] += [x,y]
  cycle=[('give',b,(obj,a)),('move',a,t),('move',a,s),('give',a,(obj,b))]
  for count in [4,8,16]:
   events=[give]+cycle*((count-4)//4)+baseline[1:];v=make(f'length{i}',str(count),n,events)
   assert len(events)==count and v['final_state']==x['final_state'];stages['length'].append(v)
 for i in range(8):
  n=names(rng);a,b,c,obj,other,s,e,t=n;dropped=obj if i%2==0 else other
  common=[('move',b,e),('drop',b,dropped),('move',b,t),('move',c,e)]
  grouped=[('drop',a,obj),('pickup',b,obj),('drop',a,other),('pickup',b,other)]+common
  interleaved=[('drop',a,obj),('drop',a,other),('pickup',b,obj),('pickup',b,other)]+common
  single=[('drop',a,obj),('pickup',b,obj),('move',c,e),('move',c,s),('move',b,e),('drop',b,obj) if dropped==obj else ('move',c,t),('move',b,t),('move',c,e)]
  cases=[make(f'objects{i}',cond,n,events,False) for cond,events in [('single_active',single),('two_grouped',grouped),('two_interleaved',interleaved)]]
  assert cases[1]['final_state']==cases[2]['final_state']
  assert [r['answer'] for r in cases[0]['rows'] if r['primary']]==[r['answer'] for r in cases[1]['rows'] if r['primary']]
  assert all(len(x['events'])==8 for x in cases);stages['objects']+=cases
 # Exclude any training/development strings other than deliberate baseline reuse within this pack.
 prior=[]
 for name,keys in [('smollm2-lora-data.json',['train_cases','eval_cases']),('smollm2-lora-mix-data.json',['train_cases','eval_cases']),('smollm2-continuation-confirmation.json',['cases'])]:
  d=json.loads((ROOT/'docs/records'/name).read_text());prior += [r['story'] for k in keys for r in d[k]]
 assert not {x['story'] for v in stages.values() for x in v}&set(prior)
 out.write_text(json.dumps(dict(stages=stages),indent=2)+'\n')
 print({s:dict(stories=len(v),questions=sum(len(x['rows']) for x in v)) for s,v in stages.items()})
if __name__=='__main__':main()
