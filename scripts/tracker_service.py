"""Bounded controlled-language tracking service; frozen extractor plus simulator."""
import json
import re
from direct_events import messages, sentence_event, parse_event as legacy_parse
from model_tools import require, fields, World, Event

VERSION = 'tracker-service-v1'
MAX_EVENTS = 100

def strict_json(text, max_chars=131072):
    require(isinstance(text, str) and len(text) <= max_chars, 'JSON input too large or not text')
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'Duplicate JSON field: ' + key)
            result[key] = value
        return result
    def constant(value):
        raise ValueError('Non-finite JSON constant: ' + value)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)

def entities_for(task):
    return {key: task[key] for key in ('people', 'rooms', 'objects')}

def validate_task(task):
    fields(task, ['people', 'rooms', 'objects', 'sentences'], ['question_object', 'queries'])
    seen = set()
    for key in ('people', 'rooms', 'objects'):
        values = task[key]
        require(isinstance(values, list) and 1 <= len(values) <= 8, 'Each role requires1..8names')
        for name in values:
            require(isinstance(name, str) and len(name) <= 40 and
                    re.fullmatch(r"[A-Za-z][A-Za-z0-9]*(?:[ '-][A-Za-z0-9]+)*", name), 'Invalid entity name')
            require(name.casefold() not in seen | {'unknown', 'none', 'null'}, 'Overlapping or reserved name')
            seen.add(name.casefold())
    require(isinstance(task['sentences'], list) and 1 <= len(task['sentences']) <= MAX_EVENTS, 'Expected1..100sentences')
    es = entities_for(task)
    for sentence in task['sentences']:
        require(isinstance(sentence, str) and len(sentence) <= 200, 'Invalid sentence')
        sentence_event(sentence, es)  # supported input only; not given to model
    if 'question_object' in task:
        require(task['question_object'] in task['objects'], 'Undeclared question object')
    if 'queries' in task:
        validate_queries(task['queries'], es)
    return json.loads(json.dumps(task))

def parse_event(text, entities):
    value = strict_json(text)
    return legacy_parse(json.dumps(value), entities)

class GenerationError(Exception):
    """A bounded response failed to produce a usable final answer."""

def run_story(task, generate, *, on_commit=None, pause_after=None, start_count=0):
    task = validate_task(task)
    require(pause_after is None or (type(pause_after) is int and pause_after > 0), 'pause_after must be positive')
    es = entities_for(task)
    world = World(tuple(es['people']), tuple(es['rooms']), tuple(es['objects']))
    entries = []
    for index, sentence in enumerate(task['sentences']):
        try:
            text = generate(messages(sentence, es))
        except GenerationError as exc:
            return dict(status='generation_failed', error=str(exc), processed=len(entries), entries=entries, snapshot=world.snapshot())
        try:
            event = parse_event(text, es)
        except (ValueError, TypeError, KeyError) as exc:
            return dict(status='invalid_event', error=str(exc), rejected=text, processed=len(entries), entries=entries, snapshot=world.snapshot())
        if event != sentence_event(sentence, es):
            return dict(status='sentence_mismatch', rejected=text, processed=len(entries), entries=entries, snapshot=world.snapshot())
        try:
            world.apply(Event(**event))
        except ValueError as exc:
            return dict(status='illegal_event', error=str(exc), rejected=text, processed=len(entries), entries=entries, snapshot=world.snapshot())
        entries.append(dict(step=index+1, sentence=sentence, event=event, text=text))
        if on_commit is not None:on_commit(entries[-1])
        if pause_after is not None and len(entries)-start_count >= pause_after and len(entries)<len(task['sentences']):
            return dict(status='paused', processed=len(entries), entries=entries, snapshot=world.snapshot())
    return dict(status='completed', processed=len(entries), entries=entries, snapshot=world.snapshot(), source='simulator_from_validated_model_events', answers=answer_queries(task, entries, world))


def validate_queries(queries, entities):
    require(isinstance(queries, list) and 1 <= len(queries) <= 32, 'Expected1..32queries')
    for query in queries:
        fields(query, ['kind', 'entity'])
        require(query['kind'] in ('location', 'holder'), 'Unknown query kind')
        allowed = entities['objects'] if query['kind'] == 'holder' else entities['people'] + entities['objects']
        require(query['entity'] in allowed, 'Undeclared query entity or unsupported role')

def answer_queries(task, entries, world):
    """Answers and supporting history are simulator outputs, not model reasoning."""
    es = entities_for(task)
    queries = task.get('queries', [dict(kind='location',entity=p) for p in es['people']] +
                       [dict(kind=k,entity=o) for o in es['objects'] for k in ('location','holder')])
    validate_queries(queries, es)
    evidence = {name:set() for name in es['people']+es['objects']}
    holders = {}; last_move = {}
    for entry in entries:
        event = entry['event'];a,p,t = event['action'],event['subject'],event['target'];i=entry['step']
        if a == 'move':
            evidence[p].add(i);last_move[p]=i
            for obj,person in holders.items():
                if person==p:evidence[obj].add(i)
        elif a == 'place':evidence[p].add(i)
        else:
            evidence[t].add(i)
            if p in last_move:evidence[t].add(last_move[p])
            if a=='pick_up':holders[t]=p
            else:holders.pop(t,None)
    output=[]
    for query in queries:
        entity=query['entity'];kind=query['kind']
        if kind=='location':
            value=world.location(entity);status='unknown' if value=='unknown' else 'known'
        else:
            value=world.holders.get(entity)
            status='held' if value is not None else ('unheld' if entity in world.object_rooms else 'unknown')
        refs=[dict(step=i,sentence=task['sentences'][i-1]) for i in sorted(evidence[entity])]
        output.append(dict(**query,value=value,status=status,evidence=refs,source='simulator_from_validated_model_events'))
    return output
