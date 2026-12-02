"""Stage 1: minimal carrier identity pairs, with role and setup-order holdouts."""
import argparse
from collections import Counter
from dataclasses import asdict
from itertools import permutations
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lessons.mini_world import Event,World
from scripts.build_mini_world import PEOPLE,OBJECTS,ROOMS,RESERVED,digest,encoded
from run_support import file_digest

HELDOUT_ROLES=set(zip(PEOPLE,PEOPLE[1:]+PEOPLE[:1]))


def build():
    rows=[]
    for carrier in PEOPLE:
        for other in PEOPLE:
            if carrier==other:continue
            role_heldout=(carrier,other) in HELDOUT_ROLES
            for obj in OBJECTS:
                if (carrier,obj) in RESERVED.values():continue
                for origin,destination in permutations(ROOMS,2):
                    for order in ('move_first','place_first'):
                        split='train' if not role_heldout and order=='move_first' else 'dev'
                        category=('carrier_move' if split=='train' else 'heldout_both' if role_heldout and order=='place_first'
                                  else 'heldout_roles' if role_heldout else 'heldout_order')
                        pair_id=digest([carrier,other,obj,origin,destination,order])
                        for variant in (0,1):
                            setup=[Event('move',carrier,origin),Event('place',obj,origin)]
                            if order=='place_first':setup.reverse()
                            events=setup+[Event('move',other,origin),Event('pick_up',carrier,obj),Event('move',carrier if variant else other,destination)]
                            world=World(people=PEOPLE,rooms=ROOMS,objects=OBJECTS)
                            text=[world.apply(e) for e in events]
                            answer=world.location(obj)
                            assert answer==(destination if variant else origin)
                            serialized=[asdict(e) for e in events];sid=digest(serialized);question=f'Where is the {obj}?'
                            rows.append({'id':digest([sid,question]),'story_id':sid,'pair_id':pair_id,'variant':variant,
                                         'split':split,'category':category,'carrier':carrier,'other':other,'setup_order':order,
                                         'query_object':obj,'story':'\n'.join(text),'question':question,'answer':answer,'events':serialized})
    return rows


def audit(rows):
    from collections import defaultdict
    pairs=defaultdict(list)
    ids=set();stories=set()
    for r in rows:
        assert r['id'] not in ids and r['story_id'] not in stories, 'Duplicate story across curriculum'
        ids.add(r['id']);stories.add(r['story_id'])
        pairs[r['pair_id']].append(r)
        assert len(r['events'])==5
        assert ((r['carrier'],r['other']) not in HELDOUT_ROLES and r['setup_order']=='move_first')==(r['split']=='train')
        assert (r['carrier'],r['query_object']) not in RESERVED.values()
        world=World(people=PEOPLE,rooms=ROOMS,objects=OBJECTS)
        observations=[world.apply(Event(**e)) for e in r['events']]
        assert r['story']=='\n'.join(observations)
        assert world.location(r['query_object'])==r['answer']
    for members in pairs.values():
        assert len(members)==2
        a,b=members
        assert a['split']==b['split']
        assert sum(x!=y for x,y in zip(a['events'],b['events']))==1
        assert a['answer']!=b['answer']


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'data/carrier-curriculum-v1')
    args=parser.parse_args()
    rows=build();audit(rows)
    args.output.mkdir(parents=True,exist_ok=False)
    for split in ('train','dev'):
        (args.output/(split+'.jsonl')).write_bytes(b''.join(encoded(r)+b'\n' for r in rows if r['split']==split))
    manifest={'schema':1,'name':'carrier-curriculum-v1','people':PEOPLE,'objects':OBJECTS,'rooms':ROOMS,
              'reserved_pickup_pairs':RESERVED,'heldout_role_assignments':sorted(HELDOUT_ROLES),
              'files':{name:file_digest(args.output/name) for name in ('train.jsonl','dev.jsonl')},
              'source_sha256':{name:file_digest(ROOT/name) for name in ('scripts/build_carrier_curriculum.py','scripts/build_mini_world.py','lessons/mini_world.py')},
              'category_counts':dict(Counter(r['category'] for r in rows)),
              'answer_counts':{split:dict(Counter(r['answer'] for r in rows if r['split']==split)) for split in ('train','dev')},
              'final_test_read':False,'label_source':'simulator replay'}
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest['category_counts'],indent=2))


if __name__=='__main__':main()
