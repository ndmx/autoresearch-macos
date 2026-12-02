"""Add one legal training setup order; preserve the carrier curriculum dev bytes."""
import argparse
from collections import Counter, defaultdict
import copy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lessons.mini_world import Event, World
from scripts.build_carrier_curriculum import build as build_original, audit as audit_original, HELDOUT_ROLES
from scripts.build_mini_world import PEOPLE, OBJECTS, ROOMS, RESERVED, digest, encoded
from scripts.evaluate_mini_world import load_split
from run_support import file_digest


def build():
    original = build_original()
    audit_original(original)
    additions = []
    for row in original:
        if row['split'] != 'train':
            continue
        r = copy.deepcopy(row)
        e = r['events']
        r['events'] = [e[2], e[0], e[1], e[3], e[4]]
        r['setup_order'] = 'other_first'
        r['pair_id'] = digest([row['pair_id'], 'other_first'])
        r['story_id'] = digest(r['events'])
        r['id'] = digest([r['story_id'], r['question']])
        world = World(people=PEOPLE, rooms=ROOMS, objects=OBJECTS)
        r['story'] = '\n'.join(world.apply(Event(**event)) for event in r['events'])
        assert world.location(r['query_object']) == row['answer']
        additions.append(r)
    return original + additions


def audit(rows):
    original = build_original()
    assert [r for r in rows if r['setup_order'] != 'other_first'] == original, 'Original rows changed'
    additions = [r for r in rows if r['setup_order'] == 'other_first']
    train = [r for r in original if r['split'] == 'train']
    assert len(additions) == len(train), 'Missing or extra augmented rows'
    for source, added in zip(train, additions):
        assert added['events'] == [source['events'][i] for i in (2, 0, 1, 3, 4)], 'Wrong setup permutation'
        for key in ('answer', 'carrier', 'other', 'query_object', 'variant', 'question', 'split', 'category'):
            assert added[key] == source[key], f'Changed {key}'
        assert added['pair_id'] == digest([source['pair_id'], 'other_first'])
    ids, stories, pairs = set(), set(), defaultdict(list)
    for r in rows:
        assert r['id'] == digest([r['story_id'], r['question']])
        assert r['story_id'] == digest(r['events'])
        assert r['id'] not in ids and r['story_id'] not in stories, 'Duplicate story'
        ids.add(r['id']); stories.add(r['story_id']); pairs[r['pair_id']].append(r)
        assert (r['carrier'], r['query_object']) not in RESERVED.values()
        if r['split'] == 'train':
            assert r['setup_order'] in ('move_first', 'other_first'), 'Held-out order leaked'
            assert (r['carrier'], r['other']) not in HELDOUT_ROLES, 'Held-out roles leaked'
        world = World(people=PEOPLE, rooms=ROOMS, objects=OBJECTS)
        assert r['story'] == '\n'.join(world.apply(Event(**e)) for e in r['events'])
        assert world.location(r['query_object']) == r['answer']
    for pair in pairs.values():
        assert len(pair) == 2
        a, b = pair
        assert a['split'] == b['split'] and a['answer'] != b['answer']
        assert sum(x != y for x, y in zip(a['events'], b['events'])) == 1
    for order in ('move_first', 'other_first'):
        counts = Counter(r['answer'] for r in rows if r['split'] == 'train' and r['setup_order'] == order)
        assert len(counts) == 3 and len(set(counts.values())) == 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT/'data/carrier-curriculum-v1')
    parser.add_argument('--output', type=Path, default=ROOT/'data/carrier-orders-v1')
    args = parser.parse_args()
    rows = build(); audit(rows)
    original = build_original()
    for split in ('train', 'dev'):
        assert load_split(args.source, split) == [r for r in original if r['split'] == split]
    dev_bytes = (args.source/'dev.jsonl').read_bytes()
    assert dev_bytes == b''.join(encoded(r)+b'\n' for r in rows if r['split'] == 'dev')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'train.jsonl').write_bytes(b''.join(encoded(r)+b'\n' for r in rows if r['split'] == 'train'))
    (args.output/'dev.jsonl').write_bytes(dev_bytes)
    manifest = {
        'schema': 1, 'name': 'carrier-orders-v1', 'people': PEOPLE, 'objects': OBJECTS, 'rooms': ROOMS,
        'reserved_pickup_pairs': RESERVED, 'heldout_role_assignments': sorted(HELDOUT_ROLES),
        'training_orders': ['move_first', 'other_first'], 'heldout_order': 'place_first',
        'files': {name: file_digest(args.output/name) for name in ('train.jsonl', 'dev.jsonl')},
        'source_dataset_sha256': {name: file_digest(args.source/name) for name in ('manifest.json', 'train.jsonl', 'dev.jsonl')},
        'source_sha256': {name: file_digest(ROOT/name) for name in ('scripts/build_carrier_orders.py', 'scripts/build_carrier_curriculum.py', 'scripts/build_mini_world.py', 'lessons/mini_world.py')},
        'category_counts': dict(Counter(r['category'] for r in rows)),
        'answer_counts': {split: dict(Counter(r['answer'] for r in rows if r['split'] == split)) for split in ('train', 'dev')},
        'final_test_read': False, 'dev_byte_identical': True, 'label_source': 'simulator replay',
    }
    (args.output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(manifest['category_counts'], indent=2))


if __name__ == '__main__':
    main()
