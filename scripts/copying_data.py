"""Checked synthetic copying targets with frozen independent comparisons."""
import json,random
from model_tools import ROOT,World,Event
from direct_events import SYSTEM,messages,sentence_event
from run_support import atomic_json,file_digest

def pools(train):
    if train:return dict(people=['Aven Moss','Aven Ross','Iris Vale','Iris Dale','Oren Beck','Oren Peck'],rooms=['upper nook','lower nook','inner bay','outer bay','east cabin','west cabin'],objects=['red wooden cup','blue wooden cup','small tin bell','large tin bell','linen cord','cotton cord'])
    return dict(people=['Juno Reed','Juno Reid','Kian West','Kian East','Neri Stone','Neri Storm'],rooms=['upper lobby','lower lobby','inner court','outer court','east lounge','west lounge'],objects=['red glass jar','blue glass jar','small brass disk','large brass disk','silk ribbon','satin ribbon'])

def events(seed,n,train=False):
    rng=random.Random(seed);pool=pools(train);rows=[];seen=set()
    while len(rows)<n:
        es={k:rng.sample(v,3 if k=='people' else 4) for k,v in pool.items()};a=['move','place','pick_up','drop'][len(rows)%4]
        p=rng.choice(es['objects'] if a=='place' else es['people']);t=rng.choice(es['rooms'] if a in ('move','place') else es['objects'])
        sentence={'move':f'{p} moves to the {t}.','place':f'The {p} is in the {t}.','pick_up':f'{p} picks up the {t}.','drop':f'{p} drops the {t}.'}[a]
        event=dict(action=a,subject=p,target=t);prompt=messages(sentence,es)[1]['content']
        if prompt in seen:continue
        seen.add(prompt);assert sentence_event(sentence,es)==event
        rows.append(dict(id=f'{seed}-{len(rows):03}',sentence=sentence,entities=es,event=event,prompt=prompt))
    return rows

def story(seed):
    rng=random.Random(seed);pool=pools(False);es={k:rng.sample(v,3 if k=='people' else 4) for k,v in pool.items()};w=World(tuple(es['people']),tuple(es['rooms']),tuple(es['objects']));ev=[];sent=[]
    def apply(e):sent.append(w.apply(Event(**e)));ev.append(e)
    for p in es['people']:apply(dict(action='move',subject=p,target=rng.choice(es['rooms'])))
    for o in es['objects']:apply(dict(action='place',subject=o,target=rng.choice(es['rooms'])))
    while len(ev)<20:
        choices=[dict(action='move',subject=p,target=r) for p in es['people'] for r in es['rooms'] if w.location(p)!=r]
        for p in es['people']:
            for o in es['objects']:
                if w.holders.get(o)==p:choices.extend([dict(action='drop',subject=p,target=o)]*6)
                elif o not in w.holders and w.location(p)==w.location(o):choices.extend([dict(action='pick_up',subject=p,target=o)]*6)
        apply(rng.choice(choices))
    return dict(id=str(seed),task=dict(**es,sentences=sent),events=ev,expected=w.snapshot())

def build():
    p=ROOT/'data/independent-tracker-v1';p.mkdir(exist_ok=False);source=events(3101,384,True);train=[]
    for row in source:
        e=row['event'];reason=f'The sentence specifies action {e["action"]}. The subject is {e["subject"]}. The target is {e["target"]}. I will preserve these exact names.'
        train.append(dict(id=row['id'],kind='event',system=SYSTEM,prompt=row['prompt'],thinking=True,answer='<think>\n'+reason+'\n</think>\n\n'+json.dumps(e)))
    old=ROOT/'data/direct-events-v1';m=json.loads((old/'manifest.json').read_text())
    for n in ['train.json','heldout.json','regression.json']:assert file_digest(old/n)==m['files'][n]
    oldtrain=json.loads((old/'train.json').read_text());train += [x for x in oldtrain if x['kind']=='event'][:128]+[x for x in oldtrain if x['kind']=='prose']
    fresh=events(3102,96);assert len(train)==544 and not {x['prompt'] for x in train}&{x['prompt'] for x in fresh}
    for n,rows in [('train',train),('train_source',source),('fresh',fresh),('stories',[story(i) for i in range(3200,3204)]),('retention',json.loads((old/'heldout.json').read_text())),('regression',json.loads((old/'regression.json').read_text()))]:atomic_json(p/(n+'.json'),rows)
    atomic_json(p/'manifest.json',dict(protocol_sha256=file_digest(ROOT/'docs/INDEPENDENT_TRACKER_PROTOCOL.md'),files={f.name:file_digest(f) for f in p.glob('*.json')},training_provenance=dict(old_train_sha256=file_digest(old/'train.json'),new_seed=3101),eval_training_allowed=False))
if __name__=='__main__':build()
