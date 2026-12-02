"""Freeze fresh teacher inputs; reviewed training pairs are built separately."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from build_qwen_concise import make
from run_support import atomic_json,file_digest

def main():
 dest=ROOT/'data/qwen-stopping-v1';assert not dest.exists();dest.mkdir()
 old={s:json.loads((ROOT/'data/qwen-concise-v1'/f'{s}.json').read_text()) for s in ['development','regression','retention']}
 seen={r['prompt'] for rows in old.values() for r in rows}
 def graph(r):return json.dumps([sorted(map(tuple,r['spec']['edges'])),r['spec']['start'],r['spec']['goal']])
 graphs={graph(r) for rows in old.values() for r in rows if r.get('family')=='planning'}
 rows=[]
 for f in ['arithmetic','tracking','planning']:
  for i in range(1000,1008):
   r=make(f,i,'development');r['id']=f'stopping-teacher-{f}-{i}'
   assert r['prompt'] not in seen;seen.add(r['prompt'])
   if f=='planning':assert graph(r) not in graphs;graphs.add(graph(r))
   rows.append(r)
 atomic_json(dest/'teacher.json',rows)
 for split,rs in old.items():atomic_json(dest/f'{split}.json',rs)
 atomic_json(dest/'inputs.json',{p.name:dict(sha256=file_digest(p)) for p in dest.glob('*.json')})
 print('Frozen24 teacher cases; no confirmation access')
if __name__=='__main__':main()
