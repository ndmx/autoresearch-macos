"""Export simulator-verified teaching targets from training stories only; no training."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lessons.mini_world import Event, World
from scripts.evaluate_mini_world import load_split
from run_support import file_digest

INSTRUCTION = ('Track the queried object using the story. Give its final holder, '
               'the holder\'s final room, and the object\'s final room. '
               'Use the labels Holder:, Holder room:, and Answer:.')


def teaching_example(row, vocabulary):
    if row['split'] != 'train':
        raise ValueError('Only training rows may become teaching examples')
    world = World(people=tuple(vocabulary['people']), rooms=tuple(vocabulary['rooms']),
                  objects=tuple(vocabulary['objects']))
    observations = [world.apply(Event(**event)) for event in row['events']]
    if '\n'.join(observations) != row['story']:
        raise ValueError('Story does not match events')
    obj = row['query_object']
    holder = world.holders.get(obj)
    if holder is None:
        raise ValueError('This pilot supports carried objects only')
    room = world.location(holder)
    answer = world.location(obj)
    if answer != row['answer'] or answer != room:
        raise ValueError('Incorrect source answer or carrier state')
    target = f'Holder: {holder}\nHolder room: {room}\nAnswer: {answer}'
    return {'id': row['id'], 'story_id': row['story_id'], 'pair_id': row['pair_id'],
            'setup_order': row['setup_order'], 'split': 'train',
            'target_source': 'simulator_verified_state_template_not_model_reasoning',
            'verified_state': {'holder': holder, 'holder_room': room, 'object_room': answer},
            'messages': [{'role': 'system', 'content': INSTRUCTION},
                         {'role': 'user', 'content': row['story']+'\nQuestion: '+row['question']},
                         {'role': 'assistant', 'content': target}]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT/'data/carrier-orders-v1')
    parser.add_argument('--output', type=Path, default=ROOT/'data/tracking-teaching-v1')
    args = parser.parse_args()
    vocabulary = json.loads((args.source/'manifest.json').read_text())
    rows = load_split(args.source, 'train')
    dev = load_split(args.source, 'dev')
    if {r['story_id'] for r in rows} & {r['story_id'] for r in dev}:
        raise ValueError('Training and development story overlap')
    examples = [teaching_example(r, vocabulary) for r in rows]
    if len({r['id'] for r in examples}) != len(examples):
        raise ValueError('Duplicate teaching example')
    args.output.mkdir(parents=True, exist_ok=False)
    for name, values in [('train.messages.jsonl', [{'messages': e['messages']} for e in examples]),
                         ('train.audit.jsonl', examples)]:
        (args.output/name).write_text(''.join(json.dumps(e, sort_keys=True)+'\n' for e in values))
    manifest = {'name': 'tracking-teaching-v1', 'examples': len(examples),
                'unique_pairs': len({e['pair_id'] for e in examples}),
                'setup_orders': dict(Counter(e['setup_order'] for e in examples)),
                'answer_counts': dict(Counter(e['verified_state']['object_room'] for e in examples)),
                'source_sha256': {name: file_digest(args.source/name) for name in ('manifest.json','train.jsonl','dev.jsonl')},
                'code_sha256': {name: file_digest(ROOT/name) for name in ('scripts/build_tracking_teaching_pack.py','lessons/mini_world.py','scripts/evaluate_mini_world.py')},
                'files_sha256': {name: file_digest(args.output/name) for name in ('train.messages.jsonl','train.audit.jsonl')},
                'final_test_read': False, 'training_launched': False,
                'limitations': ['Same 672 source stories, richer supervision; not 672 new stories',
                                'Carried objects only, no drops or unknown-location targets',
                                'Template targets verified by simulator; not sampled teacher-model reasoning',
                                'Portable messages format; existing answer-only trainer needs an explicit target/prompt adapter',
                                'No measured evidence yet that these targets improve learning']}
    (args.output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
