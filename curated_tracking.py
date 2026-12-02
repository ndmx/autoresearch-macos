"""Auditable authored language curriculum and frozen-tracker integration."""
import itertools
import random
from collections import Counter
from dataclasses import asdict
from lessons.mini_world import World, Event
from run_support import config_digest
from entity_tracker import parse_event, predict_updates

ROOMS = ['kitchen', 'garden', 'hall']
PEOPLE = ['Maya', 'Leo', 'Nora', 'Sam']
TEMPLATES = {
    'move': ['{s} moves to the {t}.', '{s} walks into the {t}.', '{s} goes to the {t}.',
             '{s} heads into the {t}.', '{s} enters the {t}.'],
    'place': ['The {s} is in the {t}.', 'The {s} lies in the {t}.', 'There is a {s} in the {t}.',
              'In the {t} lies the {s}.', 'The {s} can be found in the {t}.'],
    'pick_up': ['{s} picks up the {t}.', '{s} takes the {t}.', '{s} collects the {t}.',
                '{s} grabs the {t}.', 'The {t} is picked up by {s}.'],
}
ORDERS = list(itertools.permutations(range(3)))


def materialize(events, people, obj):
    world = World(people=tuple(people), rooms=tuple(ROOMS), objects=(obj,))
    names = sorted(people) + [obj]
    canonical = []; states = []; answers = []
    for e in events:
        canonical.append(world.apply(e))
        states.append([world.location(n) for n in names[:2]] + [world.holders.get(obj, world.location(obj))])
        answers.append(world.location(obj))
    return dict(names=names, rooms=ROOMS.copy(), events=[asdict(e) for e in events],
                canonical=canonical, states=states, answer=answers[-1],
                trajectory=config_digest([asdict(e) for e in events]))


def build(seed=20260926):
    rng = random.Random(seed); used = set(); result = {}
    for split, specs in [('train', [('curated', 336, None, False, False)]),
                         ('dev', [(c, 24, 15 if c == 'long' else 10,
                                   c in ('wording', 'both'), c in ('order', 'both'))
                                  for c in ('familiar', 'wording', 'order', 'both', 'long')])]:
        rows = []
        for category, count, fixed_length, new_words, new_order in specs:
            accepted = 0
            while accepted < count:
                holder, other = rng.sample(PEOPLE, 2); obj = rng.choice(['key', 'book'])
                room = rng.choice(ROOMS); length = fixed_length or (7 if accepted % 2 == 0 else 10)
                order_index = (accepted % 3) + (3 if new_order else 0)
                setup = [Event('move', holder, room), Event('place', obj, room), Event('move', other, room)]
                events = [setup[i] for i in ORDERS[order_index]] + [Event('pick_up', holder, obj)]
                while len(events) < length - 3:
                    events.append(Event('move', rng.choice([holder, other]), rng.choice(ROOMS)))
                base = rng.choice(ROOMS); dest = rng.choice([r for r in ROOMS if r != base])
                events += [Event('move', holder, base), Event('move', other, base)]
                pair = [materialize(events + [Event('move', mover, dest)], [holder, other], obj)
                        for mover in (holder, other)]
                if any(r['trajectory'] in used for r in pair): continue
                used.update(r['trajectory'] for r in pair)
                # Paired stories differ only in the final actor, including their wording.
                choices = [rng.choice([3, 4] if new_words else [0, 1, 2]) for _ in range(length)]
                for variant, row in enumerate(pair):
                    row.update(split=split, category=category, pair_id=f'{split}:{category}:{accepted}',
                               variant=variant, order=order_index, template_ids=choices.copy())
                    row['story'] = '\n'.join(TEMPLATES[e['action']][i].format(s=e['subject'], t=e['target'])
                                             for e, i in zip(row['events'], choices))
                    row['id'] = config_digest({'split': split, 'story': row['story']})
                    rows.append(row)
                accepted += 1
        result[split] = rows
    return result


def original_rows(rows):
    output = []
    for r in rows:
        row = materialize([Event(**e) for e in r['events']], [r['carrier'], r['other']], r['query_object'])
        if row['answer'] != r['answer'] or '\n'.join(row['canonical']) != r['story']:
            raise ValueError('Original source label mismatch')
        row.update(id=r['id'], story=r['story'], pair_id=r['pair_id'], category='original', split='train')
        output.append(row)
    return output


def schema(row):
    return 'People: ' + ', '.join(row['names'][:2]) + '. Object: ' + row['names'][2] + '. Rooms: ' + ', '.join(row['rooms']) + '.\n'


def direct_prompt(row):
    return schema(row) + 'Track the object. Answer with only its room or unknown.\n' + row['story'] + '\nAnswer:'


def event_prompt(row, text):
    return schema(row) + 'Extract action subject target. Actions: move, place, pick_up.\nEvent: ' + text + '\nResult:'


def extraction_items(rows):
    # Deduplicate at inference only; preserve occurrence frequencies for training.
    items = []
    for row in rows:
        for i, (text, e) in enumerate(zip(row['story'].splitlines(), row['events'])):
            items.append(dict(id=row['id']+':'+str(i), prompt=event_prompt(row, text),
                              target=' '.join([e['action'], e['subject'], e['target']])))
    return items


def encode(identifier, prompt_text, target, tokenizer, limit=20):
    prompt = tokenizer.encode(prompt_text, prepend=tokenizer.get_bos_token_id())
    tokens = tokenizer.encode(' ' + target) + [tokenizer.enc.encode_single_token('<|reserved_1|>')]
    if len(tokens) > limit or len(prompt)+limit > 512: raise ValueError('Context/output overflow')
    full = prompt + tokens
    return dict(id=identifier, prompt=prompt, x=full[:-1], y=[-1]*(len(prompt)-1)+tokens)


def examples(rows, arm, tokenizer):
    items = extraction_items(rows) if arm == 'hybrid' else [dict(id=r['id'], prompt=direct_prompt(r), target=r['answer']) for r in rows]
    return [encode(i['id'], i['prompt'], i['target'], tokenizer) for i in items]


def canonical_prediction(text, names, rooms):
    parts = text.split()
    if len(parts) != 3: raise ValueError('Expected three output fields')
    action, subject, target = parts
    if action not in TEMPLATES: raise ValueError('Unsupported action')
    event = TEMPLATES[action][0].format(s=subject, t=target)
    parse_event(event, names, rooms)  # Typed schema validation; not gold comparison/repair.
    return event


def hybrid_rollout(tracker, rows, extracted):
    predictions = {}; histories = {}; failures = {}
    for row in rows:
        previous = ['unknown']*3; history = []
        for i, text in enumerate(row['story'].splitlines()):
            raw = extracted[row['id']+':'+str(i)]
            try: canonical = canonical_prediction(raw, row['names'], row['rooms'])
            except ValueError as exc:
                failures[row['id']] = dict(step=i, raw=raw, reason=str(exc)); break
            states, answers = predict_updates(tracker, [row['names']], row['rooms'], [previous], [canonical])
            history.append(dict(observation=text, extracted=raw, previous=previous, state=states[0], answer=answers[0]))
            previous = states[0]
        predictions[row['id']] = history[-1]['answer'] if len(history) == len(row['story'].splitlines()) else '<invalid>'
        histories[row['id']] = history
    return predictions, histories, failures


def score(rows, predictions):
    if set(predictions) != {r['id'] for r in rows}: raise ValueError('Prediction IDs differ')
    scores = {}
    for category in ['overall'] + sorted({r['category'] for r in rows}):
        group = rows if category == 'overall' else [r for r in rows if r['category'] == category]
        pairs = {}
        for r in group: pairs.setdefault(r['pair_id'], []).append(r)
        if any(len(p) != 2 or p[0]['answer'] == p[1]['answer'] for p in pairs.values()): raise ValueError('Bad pair')
        correct = sum(predictions[r['id']] == r['answer'] for r in group)
        both = sum(all(predictions[r['id']] == r['answer'] for r in p) for p in pairs.values())
        scores[category] = dict(count=len(group), correct=correct, accuracy=correct/len(group),
                                pairs=len(pairs), both_correct=both, pair_accuracy=both/len(pairs))
    return scores


def audit(pack):
    seen = set(); result = {}
    for split, rows in pack.items():
        if len({r['id'] for r in rows}) != len(rows): raise ValueError('Duplicate IDs')
        trajectories = {r['trajectory'] for r in rows}
        if len(trajectories) != len(rows) or seen & trajectories: raise ValueError('Trajectory leakage')
        seen.update(trajectories)
        for r in rows:
            replay = materialize([Event(**e) for e in r['events']], r['names'][:2], r['names'][2])
            if any(replay[k] != r[k] for k in replay): raise ValueError('Replay differs')
            rendered = '\n'.join(TEMPLATES[e['action']][i].format(s=e['subject'], t=e['target']) for e,i in zip(r['events'], r['template_ids']))
            if rendered != r['story']: raise ValueError('Wording differs')
        score(rows, {r['id']:r['answer'] for r in rows})
        result[split] = dict(stories=len(rows), events=sum(len(r['events']) for r in rows),
                             categories=dict(Counter(r['category'] for r in rows)),
                             answers=dict(Counter(r['answer'] for r in rows)),
                             orders=dict(Counter(r['order'] for r in rows)))
    train_prompts = {t['prompt'] for t in extraction_items(pack['train'])}
    result['dev_extraction'] = {}
    for category in sorted({r['category'] for r in pack['dev']}):
        items = extraction_items([r for r in pack['dev'] if r['category'] == category])
        result['dev_extraction'][category] = dict(events=len(items), training_seen=sum(t['prompt'] in train_prompts for t in items))
    return result
