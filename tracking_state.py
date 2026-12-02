"""Explicit, simulator-checked state targets; no state labels in inference prompts."""
import re
from lessons.mini_world import Event, World
from scripts.build_tracking_teaching_pack import INSTRUCTION
from scripts.evaluate_mini_world import score
from scripts.probe_mini_world_rules import summarize


def truth(row, vocabulary):
    world = World(people=tuple(vocabulary['people']), rooms=tuple(vocabulary['rooms']), objects=tuple(vocabulary['objects']))
    story = '\n'.join(world.apply(Event(**e)) for e in row['events'])
    holder = world.holders.get(row['query_object'])
    if story != row['story'] or holder is None or world.location(row['query_object']) != row['answer']:
        raise ValueError('Invalid carrier story or label')
    return {'holder': holder, 'holder_room': world.location(holder), 'answer': world.location(row['query_object'])}


def target_text(state):
    return f"Holder: {state['holder']}\nHolder room: {state['holder_room']}\nAnswer: {state['answer']}"


def prompt_text(row):
    return INSTRUCTION+'\n'+row['story']+'\nQuestion: '+row['question']+'\nResponse:'


def encode_example(row, tokenizer, context, max_new_tokens, vocabulary):
    prompt = tokenizer.encode(prompt_text(row), prepend=tokenizer.get_bos_token_id())
    target = tokenizer.encode(' '+target_text(truth(row, vocabulary)))+[tokenizer.enc.encode_single_token('<|reserved_1|>')]
    if len(target)>max_new_tokens or len(prompt)+max_new_tokens>context:
        raise ValueError('State example exceeds output budget/context; no truncation')
    full = prompt+target
    return {'id': row['id'], 'prompt': prompt, 'x': full[:-1], 'y': [-1]*(len(prompt)-1)+target}


def parse(text):
    match = re.fullmatch(r'Holder: ([^\n]+)\nHolder room: ([^\n]+)\nAnswer: ([^\n]+)', text.strip())
    if match is None:
        return None
    return dict(zip(('holder','holder_room','answer'), match.groups()))


def evaluate(rows, predictions, vocabulary):
    if set(predictions)!={r['id'] for r in rows} or len(predictions)!=len(rows):
        raise ValueError('Exactly one generation per row required')
    parsed = {k: parse(v) for k,v in predictions.items()}
    answers = {k: p['answer'] if p else '' for k,p in parsed.items()}
    result = {'final_answer': score(rows, answers), 'pairs': summarize(rows, answers), 'state': {}}
    for category in ['overall']+sorted({r['category'] for r in rows}):
        group = rows if category=='overall' else [r for r in rows if r['category']==category]
        counts = dict(count=len(group), format_valid=0, holder_correct=0, holder_room_correct=0, all_fields_correct=0, room_answer_consistent=0)
        for row in group:
            actual = parsed[row['id']]; expected = truth(row,vocabulary)
            if actual is None:
                continue
            counts['format_valid'] += 1
            counts['holder_correct'] += actual['holder']==expected['holder']
            counts['holder_room_correct'] += actual['holder_room']==expected['holder_room']
            counts['all_fields_correct'] += actual==expected
            counts['room_answer_consistent'] += actual['holder_room']==actual['answer']
        result['state'][category] = counts
    return result
