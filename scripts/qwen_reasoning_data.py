"""Executable synthetic reasoning tasks with disjoint structural difficulty splits."""
import ast,collections,hashlib,json,random,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SUFFIX='\nGive your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.'

def route(edges,start,goal):
 q=collections.deque([[start]])
 while q:
  path=q.popleft()
  if path[-1]==goal:return path
  for a,b in edges:
   if a==path[-1] and b not in path:q.append(path+[b])
 raise ValueError('No route')

def solve(row):
 d=row['spec'];family=row['family']
 if family=='arithmetic':
  v=d['start'];steps=[]
  for op,n in d['ops']:
   before=v;v=v+n if op=='add' else v-n if op=='subtract' else v*n;steps.append(f'{before} {dict(add="+",subtract="-",multiply="*")[op]} {n} = {v}.')
  return str(v),' '.join(steps)
 if family=='planning':
  path=route(d['edges'],d['start'],d['goal']);return ','.join(path),'A breadth-first search finds a shortest route: '+', '.join(path)+f'. It uses {len(path)-1} directed edges.'
 state=dict(d['initial']);steps=[]
 for actor,dest in d['events']:
  state[actor]=dest
  steps.append(f'After moving {actor}, '+', '.join(f'{x}={state[x]}' for x in sorted(state))+'.')
 return state[d['query']],' '.join(steps)+f' The requested object is {d["query"]}.'

def make(family,i,split):
 rng=random.Random(f'{split}/{family}/{i}/v1');hard=split!='train'
 if family=='arithmetic':
  ops=[(rng.choice(['add','subtract','multiply']),rng.randint(2,12)) for _ in range(rng.randint(4,5) if hard else rng.randint(2,3))]
  d=dict(start=rng.randint(5,60),ops=ops)
  prompt=f'Start with {d["start"]}. Apply these operations in the listed order, without standard expression precedence: '+ '; then '.join(f'{op} {n}' for op,n in ops)+'. What is the final number?'
 elif family=='planning':
  nodes=list('ABCDEF' if hard else 'ABCD');rng.shuffle(nodes);edges=list(zip(nodes,nodes[1:]))
  for a in nodes:
   for b in nodes:
    if a!=b and (a,b) not in edges and rng.random()<.15:edges.append((a,b))
  rng.shuffle(edges);d=dict(edges=edges,start=nodes[0],goal=nodes[-1]);prompt='Directed roads: '+ '; '.join(f'{a} -> {b}' for a,b in edges)+f'. Find a route from {d["start"]} to {d["goal"]} using the fewest roads. Roads can only be followed in the stated direction.'
 else:
  objects=['key','coin','ring'] if hard else ['key','coin'];rooms=['hall','garden','kitchen','office'];initial={o:rng.choice(rooms) for o in objects};events=[]
  for _ in range(rng.randint(9,12) if hard else rng.randint(4,7)):
   events.append((rng.choice(objects),rng.choice(rooms)))
  d=dict(initial=initial,events=events,query=rng.choice(objects));prompt='Initially, '+', '.join(f'the {o} is in the {r}' for o,r in initial.items())+'. '+ ' '.join(f'Move the {o} to the {r}.' for o,r in events)+f' Where is the {d["query"]} now?'
 row=dict(id=f'{split}-{family}-{i:04d}',family=family,spec=d,prompt=prompt+SUFFIX)
 row['answer'],row['rationale']=solve(row);return row

def score(row,text,thinking):
 if thinking:
  if '</think>' not in text:return dict(correct=False,answer=None,error='Reasoning did not close')
  text=text.rsplit('</think>',1)[1]
 matches=re.findall(r'^\s*Answer:\s*(.*?)\s*$',text,re.M)
 if len(matches)!=1:return dict(correct=False,answer=None,error='Expected one Answer line')
 ans=matches[0].strip();correct=False
 if row['family']=='planning':
  path=[x.strip() for x in ans.split(',')];d=row['spec'];edges={tuple(e) for e in d['edges']}
  correct=bool(path) and path[0]==d['start'] and path[-1]==d['goal'] and all(e in edges for e in zip(path,path[1:])) and len(path)==len(route(d['edges'],d['start'],d['goal']))
 elif row['family']=='tracking':correct=ans.casefold()==row['answer'].casefold()
 else:correct=ans==row['answer']
 return dict(correct=correct,answer=ans,error=None if correct else 'Wrong answer or invalid/nonminimal route')

def build():
 p=ROOT/'data/qwen-reasoning-tasks-v1';p.mkdir(parents=True,exist_ok=True)
 if (p/'dataset.json').exists():raise FileExistsError('Preserve frozen dataset')
 data={};seen=set()
 for split,n in [('train',800),('development',8),('confirmation',16)]:
  rows=[]
  for family in ['tracking','arithmetic','planning']:
   i=0
   while sum(r['family']==family for r in rows)<n:
    r=make(family,i,split);i+=1
    if r['prompt'] in seen:continue
    seen.add(r['prompt']);assert solve(r)[0]==r['answer'];rows.append(r)
  random.Random(42).shuffle(rows);data[split]=rows
 for split,rows in data.items():(p/f'{split}.json').write_text(json.dumps(rows,indent=2)+'\n')
 manifest={s:dict(count=len(rows),sha256=hashlib.sha256((p/f'{s}.json').read_bytes()).hexdigest()) for s,rows in data.items()}
 (p/'dataset.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest,indent=2))
if __name__=='__main__':build()
