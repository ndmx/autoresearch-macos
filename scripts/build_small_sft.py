"""Versioned small-model SFT mixture, separate selection and final evaluation."""
import hashlib,json,random,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_smollm2_lora_data import build
from build_smollm2_lora_mix import contrasts
from build_smollm2_query_balance import both
from build_smollm2_stress import make,names
STORY_SYSTEM='Continue the story in simple English. Return only the continuation, without repeating the beginning.'
def instruction(seed,n):
 rng=random.Random(seed);out=[]
 for i in range(n):
  words=rng.sample(['apple','book','cup','duck','egg','fox','grape','hat','ink','jar','kite','leaf','moon','nest','owl','pear','queen','rain','sun','tree','urn','van','wolf','yam','zebra'],rng.randint(3,7));kind=i%4
  if kind==0:prompt='Return only the second word in this list: '+', '.join(words);answer=words[1]
  elif kind==1:prompt='Sort these words alphabetically. Return only a comma-separated list: '+', '.join(words);answer=', '.join(sorted(words))
  elif kind==2:prompt='How many words are in this list? Reply with only the integer: '+', '.join(words);answer=str(len(words))
  else:prompt='Return only a JSON object with keys "first" and "last" for this list: '+', '.join(words);answer=json.dumps({'first':words[0],'last':words[-1]})
  out.append(dict(id=f'instruction-{seed}-{i}',kind='instruction',category=str(kind),system='Follow the instruction exactly.',prompt=prompt,answer=answer))
 return out

def tracking(seed,n):return [dict(r,kind='tracking') for c in build(seed,n)+contrasts(seed+1,n) for r in both(c)]
def prose(path,n,prefix,exclude=()):
 rows=[];seen=set()
 with path.open() as f:
  for line in f:
   src=json.loads(line);text=src['text'].strip()
   if src['id']=='bd9ecac0669baae1a4128317b6bc25684f4274673402e1533a8a8a588f7c24d4':continue # Editorial rejection: oversized ball fits unchanged wagon.
   if not 60<=len(text.split())<=140 or text in seen:continue
   sentences=re.split(r'(?<=[.!?])\s+',text)
   if len(sentences)<4:continue
   prompt=' '.join(sentences[:2]);answer=' '.join(sentences[2:])
   if prompt in seen or prompt in exclude:continue
   seen.add(prompt)
   rows.append(dict(id=prefix+'-'+src['id'],kind='story',category='natural_prose',system=STORY_SYSTEM,prompt=prompt,answer=answer,source_id=src['id']))
   if len(rows)==n:return rows
 raise AssertionError('Insufficient prose examples')
def main():
 from transformers import AutoTokenizer
 rec=ROOT/'docs/records';p=rec/'small-sft-data.json';assert not p.exists()
 tok=AutoTokenizer.from_pretrained(ROOT/'data/smollm2-360m-instruct-v1',local_files_only=True)
 traintrack=tracking(160103,64);devtrack=tracking(170103,8);testtrack=tracking(180103,8)
 story=prose(ROOT/'data/prose-scale-v1/train.jsonl',1024,'prose-train')
 devstory=prose(ROOT/'data/story-scale-v1/validation.jsonl',32,'prose-dev',{r['prompt'] for r in story})
 # Exact world-state continuations: derive target sentences from independently checked QA labels.
 checked=[]
 for j in range(0,len(traintrack),4):
  rows=traintrack[j:j+4];storytext=rows[0]['prompt'].rsplit('\n',1)[0];parts=[]
  for loc,owner in [rows[:2],rows[2:]]:
   assert loc['task']=='location' and owner['task']=='holder'
   parts.append(f"The {loc['object']} is in the {loc['answer']}. "+(f"{owner['answer']} is carrying it." if owner['answer']!='nobody' else 'Nobody is carrying it.'))
  checked.append(dict(id='checked-'+rows[0]['story_id'],kind='story',category='checked_state_summary',system='Describe where both objects are and who is carrying them. Use only the facts in the story.',prompt=storytext,answer=' '.join(parts)))
 groups=dict(story=story+checked,tracking=traintrack,instruction=instruction(190103,512))
 development=devstory+devtrack+instruction(200103,32)
 test=testtrack+instruction(210103,32)
 rng=random.Random(220103)
 for i in range(8):
  n=names(rng);a,b,c,obj,other,s,e,t=n
  ev=[('drop',a,obj),('drop',a,other),('pickup',b,obj),('pickup',b,other),('move',b,e),('drop',b,obj if i%2==0 else other),('move',b,t),('move',c,e)]
  case=make(f'new-small-composition-{i}','interleaved',n,ev,False)
  test.extend(dict(r,kind='composition',slot=0 if r['primary'] else 1,story_id=case['group']) for r in case['rows'])
 prompts=[
 'Lena put a yellow ribbon in a drawer before going to school. Later, her brother opened the drawer to find some paper.',
 'A rabbit promised to bring carrots to a picnic. On the way, it met a hungry mouse.',
 'Tom lent his umbrella to Eva during the rain. When the sun came out, Tom needed to walk home.',
 'A small turtle wanted to deliver a letter across the pond. The letter had to stay dry.',
 'Mina planted a flower for her grandmother. She noticed its leaves drooping on a hot afternoon.',
 'A fox hid a wooden toy under a rock. A strong wind scattered the leaves around the rock.',
 'Two children made three sandwiches for a trip. Their friend arrived and asked to join them.',
 'A little bear dropped its lantern beside the path. It realized the lantern was missing when the forest became dark.'
 ]
 old=json.loads((rec/'smollm2-lora-data.json').read_text())['retention'];storytests=[dict(id=f'fresh-story-{i}',kind='story_generation',system=STORY_SYSTEM,prompt=v,category='fresh') for i,v in enumerate(prompts)]+[dict(r,id=f'old-story-{i}',kind='story_generation',category='retention') for i,r in enumerate(old)]
 trainprompts={r['prompt'] for rows in groups.values() for r in rows}
 for r in development+test+storytests:assert r['prompt'] not in trainprompts, r
 trainworld={r['prompt'].rsplit('\n',1)[0] for r in traintrack};assert not trainworld&{r['prompt'].rsplit('\n',1)[0] for r in devtrack+testtrack}
 assert not {r['prompt'] for r in development}&{r['prompt'] for r in test+storytests}
 lengths={}
 for name,rows in {**groups,'development':development,'test':test}.items():
  sizes=[]
  for r in rows:
   prompt=tok.apply_chat_template([{'role':'system','content':r['system']},{'role':'user','content':r['prompt']}],tokenize=True,add_generation_prompt=True)
   size=len(prompt)+len(tok.encode(r['answer'],add_special_tokens=False))+1;assert size<=512,(r.get('id'),size);sizes.append(size)
  lengths[name]=dict(min=min(sizes),max=max(sizes),examples=len(rows))
 data=dict(groups=groups,development=development,test=test,story_tests=storytests,lengths=lengths,source_hashes={str(x.relative_to(ROOT)):hashlib.sha256(x.read_bytes()).hexdigest() for x in [ROOT/'data/prose-scale-v1/train.jsonl',ROOT/'data/story-scale-v1/validation.jsonl',ROOT/'data/prose-scale-v1/manifest.json']})
 p.write_text(json.dumps(data,indent=2)+'\n');(ROOT/'docs/SMALL_SFT_DATA_SAMPLES.md').write_text('# Fixed prose sample for editorial review\n\n'+'\n\n'.join(f"## {i}\n\n{r['prompt']}\n\n{r['answer']}" for i,r in enumerate(story[:12])))
 print(json.dumps(lengths,indent=2))
if __name__=='__main__':main()
