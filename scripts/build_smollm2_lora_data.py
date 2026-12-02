"""Build paired tracking examples; replay every label through an independent checker."""
import json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from check_smollm2_tracking_cases import check
SYSTEM='Follow the user instruction using only the stated story facts. Do not repeat the story.'
def build(seed,n,unseen=False):
    rng=random.Random(seed);rows=[]
    people=['Dina','Omar','Esme','Ravi','Lena','Jules'] if unseen else ['Maya','Leo','Nora','Sam','Ava','Ben']
    rooms=['loft','den','porch','shed','lounge','basement'] if unseen else ['kitchen','garden','hall','office','bedroom','bathroom']
    objects=['bell','spool','vase','brush','clock','badge'] if unseen else ['key','book','ball','cup','coin','hat']
    for i in range(n):
        a,b,c=rng.sample(people,3);start,end,third=rng.sample(rooms,3);obj,other=rng.sample(objects,2)
        kind=['drop_order','recipient','object_identity','return_trip'][i%4]
        for variant in (0,1):
            intro=f'{a}, {b}, and {c} are in the {start}. {a} is carrying the {obj} and the {other}.'
            if kind=='drop_order':
                actions=([f'{a} puts the {obj} down in the {start}.',f'{a} walks to the {end}.'] if variant==0 else [f'{a} walks to the {end}.',f'{a} puts the {obj} down in the {end}.'])
                actions += [f'{b} walks to the {third}.',f'{a} returns to the {start}.'];room=start if variant==0 else end;holder='nobody'
            elif kind=='recipient':
                receiver=b if variant==0 else c
                actions=[f'{a} hands the {obj} to {receiver}.',f'{b} walks to the {end}.',f'{c} walks to the {third}.',f'{a} puts the {other} down in the {start}.'];room=end if variant==0 else third;holder=receiver
            elif kind=='object_identity':
                given=obj if variant==0 else other;kept=other if variant==0 else obj
                actions=[f'{a} hands the {given} to {b}.',f'{b} walks to the {end}.',f'{a} walks to the {third}.',f'{a} puts the {kept} down in the {third}.'];room=end if variant==0 else third;holder=b if variant==0 else 'nobody'
            else:
                actions=[f'{a} hands the {obj} to {b}.',f'{b} walks to the {end}.',f'{b} puts the {obj} down in the {end}.',f'{b} returns to the {start}.',f'{b} walks back to the {end}.']
                actions += [f'{b} picks up the {obj}.' if variant==0 else f'{b} leaves the {obj} where it is.',f'{b} walks to the {third}.'];room=third if variant==0 else end;holder=b if variant==0 else 'nobody'
            case=dict(id=f'{seed}-{i}-{variant}',pair=f'{seed}-{i}',category=kind,variant=variant,entity_group='unseen' if unseen else 'shared',story=intro+' '+' '.join(actions),object=obj,expected_location=room,expected_holder=holder,people=[a,b,c],rooms=[start,end,third]);check(case);rows.append(case)
    return rows

def questions(cases):
    rows=[]
    for c in cases:
        for task,q,answer,choices in [('location',f"Where is the {c['object']} now? Reply with only the room name.",c['expected_location'],c['rooms']),('holder',f"Who is carrying the {c['object']} now? Reply with only the person's name, or nobody.",c['expected_holder'],c['people']+['nobody'])]:
            rows.append(dict(case_id=c['id'],pair=c['pair'],task=task,category=c['category'],entity_group=c['entity_group'],system=SYSTEM,prompt=c['story']+'\n'+q,answer=answer,choices=choices))
    return rows

def main():
    train=build(6101,32);heldout=build(8101,4)+build(9101,4,True)
    assert len({c['story'] for c in train+heldout})==80
    prior=json.loads((ROOT/'docs/records/smollm2-tracking-cases.json').read_text())['cases']
    assert not {c['story'] for c in train+heldout}&{c['story'] for c in prior}
    old=json.loads((ROOT/'docs/records/smollm2-reference-result.json').read_text())['stories']
    retention=[dict(system='Continue the story in simple English. Return only the continuation, without repeating the beginning.',prompt=c['prompt']) for c in old if c['category']=='old']
    if not retention:
        print('Categories:',sorted({c['category'] for c in old}));raise AssertionError('Inspect category before selecting retention')
    assert len(retention)==8
    data=dict(train_cases=train,eval_cases=heldout,train=questions(train),evaluation=questions(heldout),retention=retention)
    out=ROOT/'docs/records/smollm2-lora-data.json';out.write_text(json.dumps(data,indent=2)+'\n');print('Checked 64 train stories /128 QAs;16 evaluation stories /32 QAs;8 retention prompts.')
if __name__=='__main__':main()
