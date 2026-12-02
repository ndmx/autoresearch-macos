"""Build deterministic, simulator-labelled stories; never launch training."""
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lessons.mini_world import Event, World

PEOPLE = ('Maya', 'Leo', 'Nora', 'Sam')
OBJECTS = ('key', 'book', 'coin', 'cup')
ROOMS = ('kitchen', 'garden', 'hall')
RESERVED = {'dev': ('Leo', 'key'), 'test': ('Maya', 'book')}
CATEGORIES = ('familiar', 'reserved_pair', 'long', 'unknown')


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def story(rng, split, category):
    world = World(people=PEOPLE, rooms=ROOMS, objects=OBJECTS)
    events, observations = [], []
    forbidden = set(RESERVED.values())
    if category == 'reserved_pair':
        person, query = RESERVED[split]
        forbidden.remove((person, query))
    else:
        query = rng.choice(OBJECTS)
        person = rng.choice([p for p in PEOPLE if (p, query) not in forbidden])
    unseen = query if category == 'unknown' else None

    def apply(event):
        observations.append(world.apply(event))
        events.append(asdict(event))

    if unseen is None:
        room = rng.choice(ROOMS)
        apply(Event('move', person, room))
        apply(Event('place', query, room))
        apply(Event('pick_up', person, query))
    length = rng.randint(24, 32) if category == 'long' else rng.randint(6, 12)
    while len(events) < length:
        # Enumerate legal actions rather than accepting invalid random events.
        choices = [Event('move', p, r) for p in PEOPLE for r in ROOMS
                   if world.location(p) != r]
        for obj in OBJECTS:
            if obj == unseen:
                continue
            if world.location(obj) == 'unknown':
                choices.extend(Event('place', obj, r) for r in ROOMS)
            elif obj in world.holders:
                choices.append(Event('drop', world.holders[obj], obj))
            else:
                choices.extend(Event('pick_up', p, obj) for p in PEOPLE
                               if (p, obj) not in forbidden
                               and world.location(p) == world.location(obj))
        apply(rng.choice(choices))
    story_id = digest(events)
    question = f'Where is the {query}?'
    return {'id': digest([story_id, question]), 'story_id': story_id,
            'split': split, 'category': category, 'events': events,
            'story': '\n'.join(observations), 'question': question,
            'answer': world.location(query), 'query_object': query}


def build(seed=20260925, train_size=1200, category_size=100):
    if train_size < 5 or category_size < 1:
        raise ValueError('Need at least five training stories and one per evaluation category')
    rng = random.Random(seed)
    seen, rows = set(), []
    plans = [('train', 'familiar', train_size - train_size // 5),
             ('train', 'unknown', train_size // 5)]
    plans += [(split, category, category_size) for split in ('dev', 'test')
              for category in CATEGORIES]
    for split, category, count in plans:
        accepted = 0
        for _ in range(count * 100):
            row = story(rng, split, category)
            if row['story_id'] in seen:
                continue
            seen.add(row['story_id'])
            rows.append(row)
            accepted += 1
            if accepted == count:
                break
        if accepted != count:
            raise RuntimeError('Could not generate enough unique stories')
    audit(rows)
    return rows


def audit(rows):
    ids, stories = set(), set()
    for row in rows:
        assert row['id'] not in ids and row['story_id'] not in stories, 'Duplicate story/example'
        ids.add(row['id']); stories.add(row['story_id'])
        assert row['story_id'] == digest(row['events'])
        assert row['id'] == digest([row['story_id'], row['question']])
        world = World(people=PEOPLE, rooms=ROOMS, objects=OBJECTS)
        observations, pairs = [], set()
        for event in row['events']:
            observations.append(world.apply(Event(**event)))
            if event['action'] == 'pick_up':
                pairs.add((event['subject'], event['target']))
        assert row['story'] == '\n'.join(observations)
        assert row['question'] == f"Where is the {row['query_object']}?"
        assert row['answer'] == world.location(row['query_object'])
        allowed = {RESERVED[row['split']]} if row['category'] == 'reserved_pair' else set()
        assert not (pairs & (set(RESERVED.values()) - allowed)), 'Reserved pair leaked'
        if allowed:
            assert allowed <= pairs and row['query_object'] == RESERVED[row['split']][1]
        low, high = (24, 32) if row['category'] == 'long' else (6, 12)
        assert low <= len(row['events']) <= high
        assert (row['answer'] == 'unknown') == (row['category'] == 'unknown')


def write_dataset(output, rows, seed, train_size, category_size):
    output.mkdir(parents=True, exist_ok=False)
    files = {}
    for split in ('train', 'dev', 'test'):
        payload = b''.join(encoded(row) + b'\n' for row in rows if row['split'] == split)
        name = split + '.jsonl'
        (output / name).write_bytes(payload)
        files[name] = hashlib.sha256(payload).hexdigest()
    manifest = {'schema': 1, 'seed': seed, 'train_size': train_size,
                'evaluation_stories_per_category': category_size,
                'people': PEOPLE, 'objects': OBJECTS, 'rooms': ROOMS,
                'reserved_pickup_pairs': RESERVED, 'files': files,
                'python': sys.version, 'label_source': 'deterministic simulator, not a model',
                'source_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                  for name in ('scripts/build_mini_world.py', 'lessons/mini_world.py')},
                'answer_counts': {split: dict(Counter(r['answer'] for r in rows if r['split'] == split))
                                  for split in ('train', 'dev', 'test')}}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'data/mini-world-v1')
    parser.add_argument('--seed', type=int, default=20260925)
    parser.add_argument('--train-size', type=int, default=1200)
    parser.add_argument('--category-size', type=int, default=100)
    args = parser.parse_args()
    rows = build(args.seed, args.train_size, args.category_size)
    manifest = write_dataset(args.output, rows, args.seed, args.train_size, args.category_size)
    print(json.dumps({'output': str(args.output), 'stories': len(rows), 'files': manifest['files']}, indent=2))


if __name__ == '__main__':
    main()
