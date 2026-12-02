"""Frozen balanced v2 mix and new paired evaluation, using independent label replay."""
import json,random,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_smollm2_lora_data import build,questions
from check_smollm2_tracking_cases import check

def contrasts(seed,n,unseen=False):
    rng=random.Random(seed);out=[]
    people=['Dina','Omar','Esme','Ravi','Lena','Jules'] if unseen else ['Maya','Leo','Nora','Sam','Ava','Ben']
    rooms=['loft','den','porch','shed','lounge','basement'] if unseen else ['kitchen','garden','hall','office','bedroom','bathroom']
    objects=['bell','spool','vase','brush','clock','badge'] if unseen else ['key','book','ball','cup','coin','hat']
    for i in range(n):
        a,b,c=rng.sample(people,3);start,end,third=rng.sample(rooms,3);obj,other=rng.sample(objects,2)
        kind=['own_revisit','recipient_revisit','new_retriever','two_object_redrop'][i%4]
        for v in (0,1):
            intro=f'{a}, {b}, and {c} are in the {start}. {a} is carrying the {obj} and the {other}.'
            if kind=='own_revisit':
                events=[f'{a} puts the {obj} down in the {start}.',f'{a} walks to the {end}.',f'{b} walks to the {third}.',f'{a} returns to the {start}.',f'{a} picks up the {obj}.' if v==0 else f'{a} leaves the {obj} where it is.',f'{a} walks to the {end}.'];loc=end if v==0 else start;holder=a if v==0 else 'nobody'
            elif kind=='recipient_revisit':
                events=[f'{a} hands the {obj} to {b}.',f'{b} walks to the {end}.',f'{b} puts the {obj} down in the {end}.',f'{b} returns to the {start}.',f'{c} walks to the {third}.',f'{b} walks back to the {end}.',f'{b} picks up the {obj}.' if v==0 else f'{b} leaves the {obj} where it is.',f'{b} walks to the {third}.'];loc=third if v==0 else end;holder=b if v==0 else 'nobody'
            elif kind=='new_retriever':
                events=[f'{a} puts the {obj} down in the {start}.',f'{a} walks to the {end}.',f'{b} picks up the {obj}.' if v==0 else f'{b} leaves the {obj} where it is.',f'{b} walks to the {third}.',f'{c} walks to the {end}.'];loc=third if v==0 else start;holder=b if v==0 else 'nobody'
            else:
                dropped=obj if v==0 else other
                events=[f'{a} puts the {obj} down in the {start}.',f'{a} puts the {other} down in the {start}.',f'{b} picks up the {obj}.',f'{b} picks up the {other}.',f'{b} walks to the {third}.',f'{b} puts the {dropped} down in the {third}.',f'{b} walks to the {end}.'];loc=third if v==0 else end;holder='nobody' if v==0 else b
            row=dict(id=f'{seed}-{i}-{v}',pair=f'{seed}-{i}',category=kind,variant=v,entity_group='unseen' if unseen else 'shared',story=intro+' '+' '.join(events),object=obj,expected_location=loc,expected_holder=holder,people=[a,b,c],rooms=[start,end,third]);check(row);out.append(row)
    return out

def main():
    path=ROOT/'docs/records/smollm2-lora-mix-data.json';assert not path.exists(),'Keep frozen data intact'
    old=json.loads((ROOT/'docs/records/smollm2-lora-data.json').read_text())
    # Define fresh evaluation first; no outputs are inspected during design.
    evaluation=build(18101,4)+build(19101,4,True)+contrasts(28101,4)+contrasts(29101,4,True)
    train=old['train_cases'][:32]+contrasts(26101,16)
    assert len(train)==64 and len(evaluation)==32
    assert len({r['story'] for r in train+evaluation})==96
    historical=old['train_cases']+old['eval_cases']+json.loads((ROOT/'docs/records/smollm2-tracking-cases.json').read_text())['cases']
    assert not {r['story'] for r in evaluation}&{r['story'] for r in historical}
    assert not {r['story'] for r in train[32:]}&{r['story'] for r in historical}
    for r in train+evaluation:check(r)
    for rows in [train,evaluation]:
        for pair in {r['pair'] for r in rows}:
            a,b=[r for r in rows if r['pair']==pair];assert (a['expected_location'],a['expected_holder'])!=(b['expected_location'],b['expected_holder'])
        assert sum(r['expected_holder']=='nobody' for r in rows)==len(rows)//2
    data=dict(train_cases=train,eval_cases=evaluation,train=questions(train),evaluation=questions(evaluation),retention=old['retention'],original_data_sha256=hashlib.sha256((ROOT/'docs/records/smollm2-lora-data.json').read_bytes()).hexdigest())
    path.write_text(json.dumps(data,indent=2)+'\n');print('Verified:64 train stories,32 fresh evaluation stories;50/50 holder balance;32 old+32 new training stories.')
if __name__=='__main__':main()
