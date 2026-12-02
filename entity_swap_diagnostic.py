"""Exhaustive finite-grid, frozen extractor diagnostic; no training interface."""
import itertools
from collections import defaultdict
import curated_tracking as ct
import extraction_language as lang
from run_support import config_digest

FAMILIES={'trained':lang.TRAIN,'syntax':lang.SYNTAX,'lexical':lang.LEXICAL,'both_new':lang.BOTH,
          'old_wording':{a:ts[3:] for a,ts in ct.TEMPLATES.items()}}


def build():
    rows=[]
    for family,templates in FAMILIES.items():
        for action,forms in templates.items():
            for ti,form in enumerate(forms):
                for people in itertools.permutations(ct.PEOPLE,2):
                    for obj in ('key','book'):
                        actors=people if action!='place' else (None,)
                        rooms=ct.ROOMS if action!='pick_up' else (None,)
                        for actor,room in itertools.product(actors,rooms):
                            subject=obj if action=='place' else actor
                            target=obj if action=='pick_up' else room
                            row=dict(family=family,template=ti,action=action,actor=actor,room=room,obj=obj,
                                     names=list(people)+[obj],rooms=ct.ROOMS.copy(),
                                     story=form.format(s=subject,t=target),expected=' '.join((action,subject,target)))
                            row['id']=config_digest(row);rows.append(row)
    return rows


def summarize(rows, predictions):
    if set(predictions)!={r['id']+':0' for r in rows}:raise ValueError('IDs differ')
    def correct(r):return predictions[r['id']+':0']==r['expected']
    def counts(group):
        matches=[[p==g for p,g in zip(predictions[r['id']+':0'].split(),r['expected'].split())] for r in group]
        return dict(count=len(group),exact=sum(correct(r) for r in group),
                    action=sum(m[0] for m in matches),arguments=sum(all(m[1:]) for m in matches))
    families={f:counts([r for r in rows if r['family']==f]) for f in FAMILIES}
    templates={}
    for family,forms in FAMILIES.items():
        for action,ts in forms.items():
            for ti,form in enumerate(ts):
                group=[r for r in rows if (r['family'],r['action'],r['template'])==(family,action,ti)]
                score=counts(group);score.update(text=form,behavior='all_correct' if score['exact']==score['count'] else 'all_wrong' if score['exact']==0 else 'mixed')
                templates[f'{family}/{action}/{ti}']=score
    # Group only cases that differ in the named intervention; count correctness flips.
    swaps={}
    for axis in ('actor','object','room','schema_order'):
        blocks=defaultdict(list)
        for r in rows:
            if axis=='actor' and r['actor'] is None:continue
            if axis=='room' and r['room'] is None:continue
            people=tuple(r['names'][:2]);actor=r['actor'];obj=r['obj'];room=r['room']
            if axis=='actor':actor=None
            if axis=='object':obj=None
            if axis=='room':room=None
            if axis=='schema_order':people=tuple(sorted(people))
            key=(r['family'],r['action'],r['template'],people,actor,obj,room)
            blocks[key].append(r)
        by_family={}
        for family in FAMILIES:
            groups=[g for k,g in blocks.items() if k[0]==family]
            flipped=[g for g in groups if len({correct(r) for r in g})>1]
            examples=[]
            for g in flipped[:3]:
                pair=[next(r for r in g if correct(r)),next(r for r in g if not correct(r))]
                examples.append([dict(sentence=r['story'],names=r['names'],expected=r['expected'],predicted=predictions[r['id']+':0']) for r in pair])
            by_family[family]=dict(blocks=len(groups),mixed_correctness=len(flipped),examples=examples)
        swaps[axis]=by_family
    return dict(families=families,templates=templates,swaps=swaps)
