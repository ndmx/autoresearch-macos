"""Training-only matched contrasts; preserves v1 development and final-test isolation."""
import argparse
from collections import Counter
from dataclasses import asdict
from itertools import permutations
import json
from pathlib import Path
import random
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lessons.mini_world import World,Event
from scripts.build_mini_world import PEOPLE,ROOMS,OBJECTS,RESERVED,digest,encoded
from scripts.evaluate_mini_world import load_split
from scripts.probe_mini_world_rules import build_pairs
from run_support import file_digest


def build_training(original,dev,seed=20260926):
    rng=random.Random(seed)
    retained=rng.sample([r for r in original if r['category']=='familiar'],480)
    retained += [r for r in original if r['category']=='unknown']
    vocabulary={'people':PEOPLE,'objects':OBJECTS,'rooms':ROOMS,'reserved_pickup_pairs':RESERVED}
    probes=build_pairs(vocabulary)
    forbidden={(r['story'],r['question']) for r in dev+probes}
    seen={r['story_id'] for r in original+dev}
    rows=list(retained)
    for family in ('carrier_move','drop_vs_carry'):
        for start,end in permutations(ROOMS,2):
            added=0
            for attempt in range(10000):
                if added==20:break
                obj=rng.choice(OBJECTS)
                actor=rng.choice([p for p in PEOPLE if (p,obj) not in RESERVED.values()])
                other=rng.choice([p for p in PEOPLE if p!=actor])
                prefix=[Event('place',obj,start),Event('move',actor,start),Event('pick_up',actor,obj)]
                prefix += [Event('move',other,rng.choice(ROOMS)) for _ in range(rng.randint(1,4))]
                suffix=[Event('move',other,rng.choice(ROOMS)) for _ in range(rng.randint(1,4))]
                candidates=[]
                for variant in (0,1):
                    if family=='carrier_move':
                        events=prefix+[Event('move',actor if variant else other,end)]+suffix
                    else:
                        events=prefix+[Event('drop',actor,obj) if variant==0 else Event('move',other,end),Event('move',actor,end)]+suffix
                    world=World(people=PEOPLE,rooms=ROOMS,objects=OBJECTS)
                    observations=[world.apply(e) for e in events]
                    assert world.location(obj)==(start if variant==0 else end)
                    event_dicts=[asdict(e) for e in events];sid=digest(event_dicts);question=f'Where is the {obj}?'
                    candidates.append({'id':digest([sid,question]),'story_id':sid,'split':'train','category':family,
                                       'story':'\n'.join(observations),'question':question,'answer':world.location(obj),
                                       'query_object':obj,'events':event_dicts,'variant':variant})
                if any(r['story_id'] in seen or (r['story'],r['question']) in forbidden for r in candidates):continue
                pair_id=digest([r['id'] for r in candidates])
                for row in candidates:
                    row['pair_id']=pair_id;seen.add(row['story_id']);rows.append(row)
                added+=1
            if added!=20:raise ValueError('Insufficient unique pairs')
    assert len(rows)==1200 and len({r['story_id'] for r in rows})==1200
    for row in rows:
        world=World(people=PEOPLE,rooms=ROOMS,objects=OBJECTS)
        for event in row['events']:
            if event['action']=='pick_up':assert (event['subject'],event['target']) not in RESERVED.values()
            world.apply(Event(**event))
        assert world.location(row['query_object'])==row['answer']
        assert (row['story'],row['question']) not in forbidden
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'data/mini-world-contrasts-v1')
    args=parser.parse_args()
    source=ROOT/'data/mini-world-v1'
    train=load_split(source,'train');dev=load_split(source,'dev')
    rows=build_training(train,dev)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'train.jsonl').write_bytes(b''.join(encoded(r)+b'\n' for r in rows))
    shutil.copy2(source/'dev.jsonl',args.output/'dev.jsonl')
    manifest=json.loads((source/'manifest.json').read_text())
    manifest.update(name='mini-world-contrasts-v1',seed=20260926,
                    files={name:file_digest(args.output/name) for name in ('train.jsonl','dev.jsonl')},
                    answer_counts={'train':dict(Counter(r['answer'] for r in rows)),'dev':manifest['answer_counts']['dev']},
                    source_sha256={name:file_digest(ROOT/name) for name in ('scripts/build_mini_world_contrasts.py','scripts/build_mini_world.py','scripts/probe_mini_world_rules.py','scripts/evaluate_mini_world.py','lessons/mini_world.py')},
                    source_manifest_sha256=file_digest(source/'manifest.json'),
                    final_test_reference={'path':'data/mini-world-v1/test.jsonl','sha256':manifest['files']['test.jsonl'],'opened':False},
                    recipe={'retained_familiar':480,'retained_unknown':240,'matched_pairs_per_family':120,
                            'exact_dev_or_probe_overlap':0,'max_events':max(len(r['events']) for r in rows)},
                    limitations=['Targets the same rule families as exploratory probes; exact exclusion does not imply structural independence',
                                 'New paired stories begin with place, unlike known v1 evaluation stories, giving structural story disjointness without reading test'])
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest['recipe'],indent=2))


if __name__=='__main__':main()
