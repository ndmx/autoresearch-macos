"""Balanced entity coverage with unchanged action/template occurrence schedule."""
import copy
import random
from collections import defaultdict,Counter
import entity_swap_diagnostic as diag
import extraction_language as lang
import structured_extraction as se

FRESH={
 'move':['{s} goes to a room: the {t}.','After a move to the {t}, we find {s}.'],
 'place':['The location of the {s} is the {t}.','Within the {t}, we find the {s}.'],
 'pick_up':['The {t} is what {s} takes.','The one who picks up the {t} is {s}.']}


def balanced_cases(training):
    pools=defaultdict(list)
    for row in diag.build():
        if row['family']=='trained' and row['names'][:2]==sorted(row['names'][:2]):
            pools[row['action'],row['template']].append(row)
    rng=random.Random(20261005)
    for pool in pools.values():rng.shuffle(pool)
    cursors=Counter();out=[]
    for row in training:
        for i,(event,ti) in enumerate(zip(row['events'],row['template_ids'])):
            key=(event['action'],ti);pool=pools[key];case=copy.deepcopy(pool[cursors[key]%len(pool)])
            cursors[key]+=1
            case['source_grid_id']=case['id'];case['id']=row['id']+':'+str(i)
            out.append(case)
    return out


def encode_cases(cases,tokenizer):
    out=se.observations(cases,tokenizer)
    for item,case in zip(out,cases):
        item['id']=case['id']  # retain baseline occurrence IDs and identical batch order
        action,subject,target=case['expected'].split()
        item['label']=[se.ACTIONS.index(action),item['candidates'].index(subject),item['candidates'].index(target)]
    return out


def fresh_rows(dev):
    original=[r for r in dev if not r['category'].startswith('old_')]
    return lang.render(original,FRESH,20261006,'fresh_syntax')


def audit(training,cases):
    counts=defaultdict(Counter);original=Counter()
    for row in training:
        for e,ti in zip(row['events'],row['template_ids']):original[e['action'],ti]+=1
    for c in cases:counts[c['action'],c['template']][c['source_grid_id']]+=1
    for key,values in counts.items():
        size={'move':72,'place':36,'pick_up':24}[key[0]]
        if len(values)!=size or max(values.values())-min(values.values())>1:raise ValueError('Coverage imbalance')
        if sum(values.values())!=original[key]:raise ValueError('Occurrence counts changed')
    if len(cases)!=5712 or len({c['id'] for c in cases})!=5712:raise ValueError('Bad occurrences')
    return dict(occurrences=len(cases),unique_prompts=len({c['source_grid_id'] for c in cases}),
                action_counts={a:sum(n for (action,_),n in original.items() if action==a) for a in se.ACTIONS},
                stratum_counts={str(k):dict(variants=len(v),min=min(v.values()),max=max(v.values()),total=sum(v.values())) for k,v in counts.items()})
