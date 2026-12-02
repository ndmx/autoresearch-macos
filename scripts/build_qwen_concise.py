"""Generate checked concise traces without using evaluation solutions as training targets."""
import collections,itertools,json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from qwen_reasoning_data import solve,score,SUFFIX

def shortest_with_frontiers(d):
 frontier=[d['start']];seen=set(frontier);parents={};levels=[list(frontier)]
 while d['goal'] not in seen:
  new=[]
  for a in frontier:
   for b in sorted(v for u,v in d['edges'] if u==a):
    if b not in seen:seen.add(b);parents[b]=a;new.append(b)
  if not new:raise ValueError('No route')
  frontier=new;levels.append(list(frontier))
 path=[d['goal']]
 while path[-1]!=d['start']:path.append(parents[path[-1]])
 return list(reversed(path)),levels

def checked(row):
 d=row['spec'];f=row['family']
 if f=='arithmetic':
  expr=str(d['start'])
  for op,n in d['ops']:expr=f'({expr}{dict(add="+",subtract="-",multiply="*")[op]}{n})'
  assert str(eval(expr,{'__builtins__':{}}))==row['answer']
 elif f=='tracking':assert next((r for o,r in reversed(d['events']) if o==d['query']),d['initial'][d['query']])==row['answer']
 else:
  edges={tuple(e) for e in d['edges']};nodes={n for e in edges for n in e}-{d['start'],d['goal']};minimum=None
  for n in range(len(nodes)+1):
   if any(all(e in edges for e in zip(p,p[1:])) for mid in itertools.permutations(nodes,n) for p in [[d['start'],*mid,d['goal']]]):minimum=n+1;break
  assert len(row['answer'].split(','))-1==minimum
 assert score(row,'</think>\nAnswer: '+row['answer'],True)['correct']

def make(family,i,split):
 rng=random.Random(f'concise-v1/{split}/{family}/{i}');hard=split!='train'
 if family=='arithmetic':
  d=dict(start=rng.randint(15,99),ops=[(rng.choice(['add','subtract','multiply']),rng.randint(2,15)) for _ in range(rng.randint(6,7) if hard else rng.randint(4,6))])
  prompt=f'Start with {d["start"]}. Apply these operations in the listed order, without standard expression precedence: '+'; then '.join(f'{o} {n}' for o,n in d['ops'])+'. What is the final number?'
 elif family=='tracking':
  objects=['book','cup','pen','hat'] if hard else ['book','cup','pen'];rooms=['attic','bedroom','porch','cellar'];initial={o:rng.choice(rooms) for o in objects};events=[(rng.choice(objects),rng.choice(rooms)) for _ in range(rng.randint(13,16) if hard else rng.randint(9,12))]
  d=dict(initial=initial,events=events,query=rng.choice(objects));prompt='Initially, '+', '.join(f'the {o} is in the {r}' for o,r in initial.items())+'. '+' '.join(f'Move the {o} to the {r}.' for o,r in events)+f' Where is the {d["query"]} now?'
 else:
  nodes=list('KLMNOPQR' if hard else 'ABCDEFG')[:rng.choice([7,8]) if hard else rng.choice([6,7])];rng.shuffle(nodes);edges=list(zip(nodes,nodes[1:]))
  for a in nodes:
   for b in nodes:
    if a!=b and (a,b) not in edges and rng.random()<.12:edges.append((a,b))
  rng.shuffle(edges);d=dict(edges=edges,start=nodes[0],goal=nodes[-1]);prompt='Directed roads: '+'; '.join(f'{a} -> {b}' for a,b in edges)+f'. Find a route from {d["start"]} to {d["goal"]} using the fewest roads. Roads can only be followed in the stated direction.'
 row=dict(id=f'concise-{split}-{family}-{i:04d}',family=family,spec=d,prompt=prompt+SUFFIX,kind='task',thinking=True)
 answer,rationale=solve(row)
 if family=='planning':
  path,levels=shortest_with_frontiers(d);answer=','.join(path);rationale='Breadth-first search frontiers: '+'; '.join(f'{i} roads: '+','.join(nodes) for i,nodes in enumerate(levels))+f'. The destination first appears after {len(levels)-1} roads. One shortest route is {answer}. Any equal-length valid route is acceptable; this completes the search.'
 elif family=='tracking':
  changes=[f'{o} -> {r}' for o,r in d['events'] if o==d['query']];rationale=f'Track only the requested {d["query"]}. Initially: {d["initial"][d["query"]]}. Its moves: '+('; '.join(changes) if changes else 'none')+f'. Other objects do not move it. Final location: {answer}.'
 row.update(answer=answer,rationale=rationale);checked(row);return row

def build():
 dest=ROOT/'data/qwen-concise-v1';assert not dest.exists();dest.mkdir()
 old=json.loads((ROOT/'data/qwen-reasoning-tasks-v1/development.json').read_text());seen={r['prompt'] for r in old};oldgraphs={json.dumps([sorted(map(tuple,r['spec']['edges'])),r['spec']['start'],r['spec']['goal']]) for r in old if r['family']=='planning'};splits={}
 for split,n in [('train',128),('development',8)]:
  rows=[]
  for f in ['tracking','arithmetic','planning']:
   i=0;count=0
   while count<n:
    r=make(f,i,split);i+=1
    if r['prompt'] in seen:continue
    if f=='planning' and json.dumps([sorted(map(tuple,r['spec']['edges'])),r['spec']['start'],r['spec']['goal']]) in oldgraphs:continue
    seen.add(r['prompt']);rows.append(r);count+=1
  random.Random(42).shuffle(rows);splits[split]=rows
 source=ROOT/'docs/records/plan-sft-data.json';prose=[r for r in json.loads(source.read_text())['train'] if r['kind']=='prose'];assert len(prose)==64
 for r in prose:splits['train'].append(dict(id=r['id'],kind='prose',thinking=False,system=r['system'],prompt=r['prompt'],answer=r['answer']))
 splits['regression']=old;splits['retention']=json.loads((ROOT/'data/qwen-reasoning-tasks-v1/retention.json').read_text())
 for k,v in splits.items():atomic_json(dest/(k+'.json'),v)
 manifest=dict(splits={k:dict(count=len(v),sha256=file_digest(dest/(k+'.json'))) for k,v in splits.items()},prose_source_sha256=file_digest(source),builder_sha256=file_digest(__file__),independent_checks='Arithmetic nested expression, reverse event scan, exhaustive simple-path minimality on408 reasoning rows',confirmation='Not accessed')
 atomic_json(dest/'manifest.json',manifest);atomic_json(ROOT/'docs/records/qwen-concise-data.json',manifest);print(json.dumps(manifest,indent=2))
if __name__=='__main__':build()
