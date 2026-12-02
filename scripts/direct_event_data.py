"""Separate synthetic train/development/heldout pools and checked native SFT."""
import json,random
from model_tools import ROOT,World,Event
from direct_events import messages,SYSTEM,sentence_event

def events(seed,n,train=False,exclude=()):
 rng=random.Random(seed);rows=[];seen=set(exclude)
 people=['Ari','Aria','Ivo','Ivan','Lina','Liam'] if train else ['Mira','Miran','Noor','Nora','Eli','Elia']
 rooms=['red hall','blue hall','loft','workshop'] if train else ['east room','west room','garden','kitchen']
 objects=['red cup','blue cup','map','hat'] if train else ['brass key','silver key','book','ball']
 while len(rows)<n:
  action=['move','place','pick_up','drop'][len(rows)%4]
  es=dict(people=rng.sample(people,2),rooms=rng.sample(rooms,3),objects=rng.sample(objects,2))
  subject=rng.choice(es['objects'] if action=='place' else es['people']);target=rng.choice(es['rooms'] if action in ['move','place'] else es['objects'])
  event=dict(action=action,subject=subject,target=target)
  sentence={'move':f'{subject} moves to the {target}.','place':f'The {subject} is in the {target}.','pick_up':f'{subject} picks up the {target}.','drop':f'{subject} drops the {target}.'}[action]
  prompt=messages(sentence,es)[1]['content']
  if prompt in seen:continue
  seen.add(prompt);assert sentence_event(sentence,es)==event
  rows.append(dict(id=f'{seed}-{len(rows):03}',sentence=sentence,entities=es,event=event,prompt=prompt))
 return rows

def stories():
 rng=random.Random(929106);rows=[]
 for i in range(20):
  p,q=rng.sample(['Mira','Miran','Noor','Nora','Eli','Elia'],2);a,b,c=rng.sample(['east room','west room','garden','kitchen'],3);x,y=rng.sample(['brass key','silver key','book','ball'],2)
  ev=[('move',p,a),('move',q,c),('place',x,a),('place',y,c),('pick_up',p,x),('move',p,b)];expected=b
  if i%4==0:ev += [('drop',p,x),('move',p,c)]
  elif i%4==1:ev += [('move',p,c)];expected=c
  elif i%4==2:ev += [('drop',p,x),('move',q,b),('pick_up',q,x),('move',q,a)];expected=a
  else:ev += [('pick_up',q,y),('move',q,a)]
  w=World((p,q),(a,b,c),(x,y));sentences=[w.apply(Event(*e)) for e in ev];assert w.location(x)==expected
  rows.append(dict(id=f'direct-story-{i:02}',people=[p,q],rooms=[a,b,c],objects=[x,y],sentences=sentences,question_object=x,events=[dict(action=u,subject=v,target=z) for u,v,z in ev],expected=expected))
 return rows

def encode(tok,row):
 prefix=tok.apply_chat_template(([dict(role='system',content=row['system'])] if row.get('system') else [])+[dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True,enable_thinking=row['thinking'])
 return prefix+tok.encode(row['answer'],add_special_tokens=False)+[tok.eos_token_id],len(prefix)

def build():
 from run_support import atomic_json,file_digest
 p=ROOT/'data/direct-events-v1';p.mkdir(exist_ok=False)
 dev=events(1101,32);held=events(1102,64,exclude=[x['prompt'] for x in dev]);source=events(1103,256,True)
 train=[]
 for x in source:
  e=x['event'];rationale=f'The sentence specifies action {e["action"]}. The subject is {e["subject"]}. The target is {e["target"]}. I will preserve these exact names.'
  train.append(dict(id=x['id'],kind='event',system=SYSTEM,prompt=x['prompt'],thinking=True,answer='<think>\n'+rationale+'\n</think>\n\n'+json.dumps(e),event=e))
 prose=[x for x in json.loads((ROOT/'docs/records/plan-sft-data.json').read_text())['train'] if x['kind']=='prose'][:32]
 train.extend(dict(id=x['id'],kind='prose',system=x['system'],prompt=x['prompt'],thinking=False,answer=x['answer']) for x in prose)
 regression=[dict(id='add',prompt='What is 17 + 26? Return only the number.',expected='43'),dict(id='mul',prompt='What is 9 times 8? Return only the number.',expected='72'),dict(id='sort',prompt='Sort these numbers from smallest to largest: 8, 2, 5. Return only comma-separated numbers without spaces.',expected='2,5,8'),dict(id='opposite',prompt='What is the opposite of hot? Return one lowercase word.',expected='cold'),dict(id='copy',prompt='Repeat exactly: amber lantern',expected='amber lantern'),dict(id='count',prompt='How many items are in this list: apple, pear, plum? Return only the number.',expected='3'),dict(id='prose-1',prompt='Write two simple sentences about a child returning a lost glove to its owner.'),dict(id='prose-2',prompt='Write two simple sentences about a rainy walk that ends at home.')]
 for name,rows in [('development',dev),('heldout',held),('train',train),('train_source',source),('stories',stories()),('regression',regression)]:atomic_json(p/(name+'.json'),rows)
 manifest=dict(files={f.name:file_digest(f) for f in p.glob('*.json')},protocol_sha256=file_digest(ROOT/'docs/DIRECT_EVENTS_PROTOCOL.md'),prose_source_sha256=file_digest(ROOT/'docs/records/plan-sft-data.json'),training='256 deterministic checked extraction targets with synthetic concise rationales plus32 training-origin prose rows',split='Disjoint train/eval entity vocabularies; no eval outputs reused for training')
 atomic_json(p/'manifest.json',manifest)
if __name__=='__main__':build()
