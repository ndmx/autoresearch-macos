"""Checked short stories: authored prose rendered from legal symbolic trajectories."""
import copy
import hashlib
import itertools
import json
import random

PEOPLE=('Maya','Leo','Nora','Sam','Lily','Ben')
OBJECTS=('key','book','cup','ball')
ROOMS=('kitchen','garden','hall')
KINDS=('deliver','collect','recover','relay')


def apply(state,event):
    """Independent state transition contract; illegal actions fail closed."""
    s=copy.deepcopy(state);op,*a=event
    if op=='move':
        person,room=a;assert person in s['people'] and room in ROOMS;s['people'][person]=room
    elif op=='pickup':
        person,obj=a;assert s['objects'][obj]==('room',s['people'][person]);s['objects'][obj]=('person',person)
    elif op=='drop':
        person,obj=a;assert s['objects'][obj]==('person',person);s['objects'][obj]=('room',s['people'][person])
    elif op=='give':
        person,obj,recipient=a
        assert person!=recipient and s['objects'][obj]==('person',person) and s['people'][person]==s['people'][recipient]
        s['objects'][obj]=('person',recipient)
    else:raise ValueError(op)
    return s


def render(e):
    op,*a=e
    if op=='move':return f'{a[0]} walked to the {a[1]}.'
    if op=='pickup':return f'{a[0]} picked up the {a[1]}.'
    if op=='drop':return f'{a[0]} put down the {a[1]}.'
    if op=='give':return f'{a[0]} gave the {a[1]} to {a[2]}.'
    raise ValueError(op)


def check(row,events=None):
    state=copy.deepcopy(row['initial'])
    # JSON storage turns location tuples into lists.
    state['objects']={k:tuple(v) for k,v in state['objects'].items()}
    for e in row['prefix_events']:state=apply(state,e)
    initial_other=state['objects'][row['distractor']]
    for e in row['target_events'] if events is None else events:state=apply(state,e)
    obj,owner=row['goal'];assert state['objects'][obj]==('person',owner)
    assert state['objects'][row['distractor']]==initial_other
    return state


def make(kind,people,obj,rooms,variant=0):
    actor,recipient,helper=people;start,dest,unused=rooms
    other=OBJECTS[(OBJECTS.index(obj)+1)%len(OBJECTS)]
    people_state={actor:start,recipient:dest,helper:start}
    initial={'people':people_state,'objects':{obj:('person',actor),other:('person',recipient)}}
    prefix=[]
    if kind=='collect':initial['objects'][obj]=('room',start)
    if kind=='recover':prefix=[('drop',actor,obj),('move',actor,dest)]
    if kind in ('deliver','relay'):
        setup=f'{actor} was in the {start} with a {obj}.'
    elif kind=='collect':setup=f'{actor} was in the {start}. A {obj} lay in the {start}.'
    else:setup=f'{actor} was in the {start} with a {obj}.'
    setup+=f' {recipient} was in the {dest}. {helper} was in the {start}.'
    distraction=f'{recipient} held a {other}.'
    carrier=helper if kind in ('recover','relay') else actor
    goal=f'{recipient} needed the {obj}. {carrier} promised to bring the {obj} to {recipient}.'
    if kind=='relay':goal=f'{actor} asked {helper} to bring the {obj} to {recipient}.'
    events=[]
    if kind in ('collect','recover'):events.append(('pickup',carrier,obj))
    if kind=='relay':events.append(('give',actor,obj,helper))
    events += [('move',carrier,dest),('give',carrier,obj,recipient)]
    history=' '.join(render(e) for e in prefix)
    # Evaluation variant changes where the goal/distraction appear, preserving legality.
    chunks=[setup,history,distraction,goal] if variant==0 else [setup,goal,history,distraction]
    prompt=' '.join(x for x in chunks if x)
    completion=' '+' '.join(map(render,events))
    row=dict(kind=kind,people=list(people),object=obj,rooms=list(rooms),variant=variant,initial=initial,prefix_events=prefix,target_events=events,goal=[obj,recipient],distractor=other,prompt=prompt,completion=completion)
    check(row)
    negatives={}
    for label in ('character','object','goal'):
        bad=copy.deepcopy(events)
        if label=='character':bad[0]=tuple([bad[0][0],recipient,*bad[0][2:]])
        elif label=='object':bad=[tuple(other if v==obj else v for v in e) for e in bad]
        else:bad=[tuple(unused if v==dest else v for v in e) for e in bad]
        try:check(row,bad)
        except (AssertionError,KeyError):pass
        else:raise AssertionError('Corruption unexpectedly valid')
        negatives[label]=' '+' '.join(map(render,bad))
    row['negatives']=negatives
    row['id']=hashlib.sha256(json.dumps([kind,people,obj,rooms,variant]).encode()).hexdigest()[:16]
    return row


def build():
    pools={'train':[],'combinations':[],'arrangements':[]}
    triples=list(itertools.permutations(PEOPLE,3))
    # Whole unordered triples withheld, preventing role permutations from leaking.
    held={tuple(sorted(x)) for x in (('Maya','Leo','Nora'),('Sam','Lily','Ben'),('Maya','Lily','Sam'),('Leo','Nora','Ben'))}
    for kind,people,obj,rooms in itertools.product(KINDS,triples,OBJECTS,itertools.permutations(ROOMS)):
        split='combinations' if tuple(sorted(people)) in held else 'train'
        pools[split].append(make(kind,people,obj,rooms))
    # Fixed balanced subset of each family, before any checkpoint scoring.
    selected={}
    for split,limit in [('train',768),('combinations',24)]:
        rng=random.Random(20260925);selected[split]=[]
        for kind in KINDS:
            rows=[r for r in pools[split] if r['kind']==kind];rng.shuffle(rows);selected[split]+=rows[:limit]
    selected['arrangements']=[make(r['kind'],r['people'],r['object'],r['rooms'],1) for r in selected['combinations']]
    assert not ({r['prompt'] for r in selected['train']}&{r['prompt'] for r in selected['combinations']+selected['arrangements']})
    return selected


def encode(row,tokenizer):
    import numpy as np
    bos=tokenizer.get_bos_token_id();prefix=tokenizer.encode(row['prompt'],prepend=bos)
    ids=tokenizer.encode(row['prompt']+row['completion'],prepend=bos)
    if ids[:len(prefix)]!=prefix:raise ValueError('Tokenizer merges prompt boundary')
    # Explicit stop target and loss mask carried through packing in high bits.
    ids=ids+[bos];encoded=np.asarray(ids,dtype=np.int64)
    assert max(ids)<65536
    encoded[len(prefix):] |= 1<<16
    return encoded


def batches(base,rows,tokenizer,seed,arm):
    import numpy as np
    from document_data import load_pools,weighted_records,packed_batches
    pools,_=load_pools(base/'data/story-scale-v1','train')
    broad=packed_batches(weighted_records({'stories':pools['stories']},{'stories':1},seed+2000),4,2048)
    short=packed_batches(weighted_records({'short':[encode(r,tokenizer) for r in rows]},{'short':1},seed+3000),2,2048)
    while True:
        x,y=next(broad);x=x.copy();y=y.copy();mask=np.ones_like(y,dtype=bool)
        if arm=='targeted':
            sx,sy=next(short);x[2:]=sx&65535;y[2:]=sy&65535;mask[2:]=(sy>>16).astype(bool)
        yield x,y,mask
