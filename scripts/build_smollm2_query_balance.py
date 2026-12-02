"""Freeze a query-role-only comparison with simulator-checked labels."""
import copy,json,random,re
from pathlib import Path
from build_smollm2_lora_data import build,questions
from build_smollm2_lora_mix import contrasts
from build_smollm2_stress import make,names
from check_smollm2_tracking_cases import check
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def both(c):
 a,b,person,start=re.fullmatch(r'(\w+), (\w+), and (\w+) are in the (\w+)',c['story'].split('. ')[0]).groups()
 actor,obj,other=re.search(r'(\w+) is carrying the (\w+) and the (\w+)',c['story']).groups();events=[]
 for text in c['story'].split('. ')[2:]:
  text=text.rstrip('.')
  if m:=re.fullmatch(r'(\w+) (?:walks to|returns to|walks back to) the (\w+)',text):events.append(('move',m[1],m[2]))
  elif m:=re.fullmatch(r'(\w+) hands the (\w+) to (\w+)',text):events.append(('give',m[1],(m[2],m[3])))
  elif m:=re.fullmatch(r'(\w+) puts the (\w+) down in the (\w+)',text):events.append(('drop',m[1],m[2]))
  elif m:=re.fullmatch(r'(\w+) picks up the (\w+)',text):events.append(('pickup',m[1],m[2]))
  elif re.fullmatch(r'(\w+) leaves the (\w+) where it is',text):pass
  else:raise AssertionError(text)
 rooms=[r for r in c['rooms'] if r!=start];sim=make(c['id'],c['category'],(a,b,person,obj,other,start,*rooms),events,False)
 out=[]
 for slot,item in enumerate([obj,other]):
  owner=sim['final_state']['holders'][item];loc=sim['final_state']['people'][owner] if owner else sim['final_state']['ground'][item]
  v=dict(c,id=c['id']+f'-slot{slot}',object=item,expected_location=loc,expected_holder=owner or 'nobody');check(v)
  if slot==0:assert (loc,owner or 'nobody')==(c['expected_location'],c['expected_holder'])
  for row in questions([v]):out.append(dict(row,story_id=c['id'],slot=slot,object=item))
 return out

def main():
 p=REC/'smollm2-query-balance-data.json';assert not p.exists()
 old=json.loads((REC/'smollm2-lora-mix-data.json').read_text());train=[both(c) for c in old['train_cases']]
 fresh=build(58107,4)+build(59107,4,True)+contrasts(68107,4)+contrasts(69107,4,True)
 seen=[]
 for f,keys in [('smollm2-lora-data.json',['train_cases','eval_cases']),('smollm2-lora-mix-data.json',['train_cases','eval_cases']),('smollm2-continuation-confirmation.json',['cases'])]:
  d=json.loads((REC/f).read_text());seen.extend(c['story'] for k in keys for c in d[k])
 stress=json.loads((REC/'smollm2-stress-data.json').read_text());seen.extend(c['story'] for stage in stress['stages'].values() for c in stage)
 assert not set(seen)&{c['story'] for c in fresh};assert len({c['story'] for c in fresh})==32
 comp=[];rng=random.Random(78107)
 for i in range(8):
  n=names(rng);a,b,c,obj,other,s,e,t=n
  events=[('drop',a,obj),('drop',a,other),('pickup',b,obj),('pickup',b,other),('move',b,e),('drop',b,obj if i%2==0 else other),('move',b,t),('move',c,e)]
  case=make(f'fresh-composition-{i}','interleaved',n,events,False);assert case['story'] not in seen
  for r in case['rows']:comp.append(dict(r,slot=0 if r['primary'] else 1,story_id=case['group']))
 schedules={}
 for seed in [42,43]:
  rng=random.Random(seed);indices=list(range(128));rng.shuffle(indices);extra=list(range(128));rng.shuffle(extra);indices+=extra[:32]
  slots=[0,1]*80;rng.shuffle(slots)
  schedules[str(seed)]=[dict(story=j//2,task=j%2,slot=slot) for j,slot in zip(indices,slots)]
  assert sum(slots)==80
 data=dict(train_cases=old['train_cases'],train_by_story=train,fresh_cases=fresh,evaluation=[r for c in fresh for r in both(c)],composition=comp,retention=old['retention'],schedules=schedules,fit=[r for i in list(range(0,32,4))+list(range(32,64,4)) for r in train[i]])
 p.write_text(json.dumps(data,indent=2)+'\n');print('Frozen:64 unchanged training stories;128 fresh questions;32 composition questions;64 fit questions;8 retention prompts.')
if __name__=='__main__':main()
