"""Checked action-rendering pairs, separate evaluation entities and prose retention."""
import json,random,copy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest
from tracker_guided_writer import track,plan,sentence,validate_text
from writer_prompts import system_prompt

def prompt(case):
 return case['story']+'\nVerified current facts: '+json.dumps(track(case))+'\nValid next actions, in order: '+json.dumps(plan(track(case)))+'\nWrite a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.'
def main():
 from transformers import AutoTokenizer
 dst=ROOT/'docs/records/plan-sft-data.json';assert not dst.exists()
 src=ROOT/'docs/records/tracker-writer-data.json';base=json.loads(src.read_text())['cases'];train=[];evaluation=[]
 people=['Ada','Finn','Iris','Noel','Rosa','Theo','Uma','Will','Zara','Owen','June','Max','Cora','Eli','Nia','Hugo']
 items={'supply':['water','tea'],'location':['book','ribbon'],'ownership':['ruler','basket'],'tools':['spoon','shovel']}
 testitems={'supply':['peach juice','cocoa','oat milk','mint tea'],'location':['wallet','watch','badge','pouch'],'ownership':['guitar','binoculars','umbrella','dictionary'],'tools':['trowel','screwdriver','whisk','marker']}
 families=list(items)
 for split,count in [('train',32),('evaluation',4)]:
  for f in families:
   for i in range(count):
    if split=='train':a,b=people[i%16],people[(i+5)%16];item=items[f][i//16];rooms=['kitchen','hall']
    else:a,b=[('Niko','Selma'),('Ravi','Elena'),('Imani','Luca'),('Sora','Benji')][i];item=testitems[f][i];rooms=['cellar','balcony']
    pair=[]
    for branch in [0,1]:
     original=next(c for c in base if c['id']==f'{f}-0-{branch}');text=json.dumps(original)
     olditem=original['initial']['item']
     if f=='tools':text=text.replace('chisels',item+'s')
     for old,new in [('Mina',a),('Reed',b),(olditem,item),('attic',rooms[0]),('porch',rooms[1])]:text=text.replace(old,new)
     c=json.loads(text);c['id']=f'{split}-{f}-{i}-{branch}';s=track(c);actions=plan(s);answer=' '.join(sentence(s,x) for x in actions);validate_text(s,answer)
     if split=='evaluation' and i>=2:
      if f=='supply':c['story']=f'{b} is waiting for a cup of {item} from {a}. The jug '+('is empty after a visitor drank its last cup. ' if branch==0 else 'still holds its single cup. ')+f'More {item} is available in the kitchen if necessary.'
      elif f=='location':c['story']=f'A bag and a {item} were in the cellar. The {item} was '+('inside' if branch else 'beside')+f' the bag. {b} moved the bag to the balcony. {a} wants to retrieve the {item}.'
      elif f=='ownership':c['story']=f'The {item} belongs to {s["owner"]}, and {a} has just finished using it. Its owner must put it away after any necessary return.'
      else:c['story']=f'{a} and {b} want to start work together with one {item} each. '+('Only one remains on the table after somebody took the other. ' if branch==0 else 'Two are available on the table. ')+f'An extra {item} can be fetched if needed.'
     row=dict(id=c['id'],system=system_prompt(),prompt=prompt(c),answer=answer,kind='task',family=f,case=c,split_condition='changed_wording' if split=='evaluation' and i>=2 else 'familiar_wording')
     pair.append(row);(train if split=='train' else evaluation).append(row)
    for j in [0,1]:
     try:validate_text(track(pair[j]['case']),pair[1-j]['answer'])
     except ValueError:pass
     else:raise AssertionError('Opposite branch accepted')
 prosepath=ROOT/'docs/records/small-state-pairs-data.json';prose=[r for r in json.loads(prosepath.read_text())['groups']['story'] if r.get('category')!='state_pair'];prose=random.Random(270927).sample(prose,64)
 train += [dict(id='prose-'+r['id'],system=r['system'],prompt=r['prompt'],answer=r['answer'],kind='prose') for r in prose]
 retention=[
 ('A paper boat','Liora folded a paper boat and placed it in a shallow stream. It caught on a small stone.','Resolve caught boat coherently; keep Liora and paper boat.'),
 ('A quiet gift','Davin wrapped a handmade cup for his friend. He wanted to leave it as a surprise by her door.','Deliver gift coherently; no unexplained owner/object change.'),
 ('An open window','Meena opened a window to cool her room. A gust scattered her drawings across the floor.','Respond to wind/scattered drawings coherently.'),
 ('A tired dog','Tobin and his dog reached a shady tree after a long walk. The dog lay down to rest.','Plausible continuation preserving dog rest and characters.'),
 ('A wrong turn','Zuri followed a trail toward the pond. At a fork she realized the path she chose led uphill.','Coherent navigation response without unexplained teleport.'),
 ('A wet bench','Orin wanted to sit outside with a book, but rain had left the bench wet.','Plausible response to wet bench; preserve book/person.'),
 ('A loose wheel','Maren pulled a toy cart toward the gate. One wheel wobbled and came off.','Address broken cart without simply assuming repaired wheel.'),
 ('An evening light','Kavi was reading as evening darkened the room. A lamp stood on the table beside him.','Coherent response to low light; preserve person/activity.')]
 retention=[dict(id=f'prose-check-{i}',system=system_prompt(),prompt=p,constraint=c,title=t,kind='retention') for i,(t,p,c) in enumerate(retention)]
 assert len(train)==320 and len(evaluation)==32
 assert len({r['prompt'] for r in train})==320
 assert not {r['prompt'] for r in train}&{r['prompt'] for r in evaluation+retention}
 tok=AutoTokenizer.from_pretrained(ROOT/'data/smollm2-reference-v1',local_files_only=True)
 lengths=[len(tok.apply_chat_template([dict(role='system',content=r['system']),dict(role='user',content=r['prompt'])],tokenize=True,add_generation_prompt=True))+len(tok.encode(r['answer'],add_special_tokens=False))+1 for r in train];assert max(lengths)<=384
 data=dict(train=train,evaluation=evaluation,retention=retention,max_training_tokens=max(lengths),source_sha256={str(p.relative_to(ROOT)):file_digest(p) for p in [src,prosepath]})
 dst.write_text(json.dumps(data,indent=2)+'\n');print('train',len(train),'evaluation',len(evaluation),'retention',len(retention),'max tokens',max(lengths))
if __name__=='__main__':main()
