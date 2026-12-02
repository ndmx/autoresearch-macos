"""One observed event plus a state; chained inference never receives gold states."""
import re
from collections import Counter
from run_support import config_digest
from tracking_trace import columns, truth, readout
from scripts.evaluate_mini_world import score
from scripts.probe_mini_world_rules import summarize


def prompt_text(names, previous, event):
    return ('Update state for one event. Columns: '+ ' '.join(names)+'. '
            'People values are rooms or unknown. Object value is its holder, room, or unknown. '
            'Write three new values, then Answer: object room.\nState: '+ ' '.join(previous)+
            '\nEvent: '+event+'\nNext:')


def target_text(state, answer):
    return ' '.join(state)+'\nAnswer: '+answer


def transitions(row, vocabulary):
    expected=truth(row,vocabulary)
    events=row['story'].splitlines()
    previous=['unknown']*3
    result=[]
    for i,(event,state) in enumerate(zip(events,expected['states']),1):
        prompt=prompt_text(expected['columns'],previous,event)
        result.append({'id':row['id']+f':{i}', 'story_id':row['story_id'],
                       'source_id':row['id'], 'split':row['split'], 'category':row['category'],
                       'step':i, 'columns':expected['columns'], 'previous':previous,
                       'event':event, 'state':state,
                       'answer':readout(state,expected['columns'],vocabulary['rooms']),
                       'prompt':prompt, 'transition_key':config_digest(prompt)})
        previous=state
    return result


def build_rows(rows,vocabulary):
    if any(r['split']!='train' for r in rows):
        raise ValueError('Training export cannot consume evaluation stories')
    examples=[t for r in rows for t in transitions(r,vocabulary)]
    if len({t['id'] for t in examples})!=len(examples):raise ValueError('Duplicate transition ID')
    return examples


def audit(train_rows,dev_rows,vocabulary):
    if {r['story_id'] for r in train_rows}&{r['story_id'] for r in dev_rows}:
        raise ValueError('Whole-story leakage')
    training=build_rows(train_rows,vocabulary)
    keys={t['transition_key'] for t in training}
    outputs={}
    for t in training:
        value=target_text(t['state'],t['answer'])
        if t['transition_key'] in outputs and outputs[t['transition_key']]!=value:
            raise ValueError('Same input has conflicting targets')
        outputs[t['transition_key']]=value
    prefixes={tuple(r['story'].splitlines()[:i]) for r in train_rows for i in range(1,6)}
    groups={}
    for cat in ['overall']+sorted({r['category'] for r in dev_rows}):
        group=dev_rows if cat=='overall' else [r for r in dev_rows if r['category']==cat]
        local=[t for r in group for t in transitions(r,vocabulary)]
        groups[cat]={'stories':len(group),'transitions':len(local),
                     'unique_transitions':len({t['transition_key'] for t in local}),
                     'seen_transition_instances':sum(t['transition_key'] in keys for t in local),
                     'unseen_transition_instances':sum(t['transition_key'] not in keys for t in local),
                     'seen_by_step':[sum(t['transition_key'] in keys for t in local if t['step']==i) for i in range(1,6)],
                     'shared_text_prefixes_by_step':[sum(tuple(r['story'].splitlines()[:i]) in prefixes for r in group) for i in range(1,6)]}
    return {'whole_story_overlap':0,'training_stories':len(train_rows),
            'training_transitions':len(training),'unique_training_transitions':len(keys),
            'dev':groups,'policy':'Keep naturally shared local operations; no dev-derived training rows. Whole-story composition remains held out.'}


def encode_prompt(identifier,text,tokenizer,context,limit):
    prompt=tokenizer.encode(text,prepend=tokenizer.get_bos_token_id())
    if len(prompt)+limit>context:raise ValueError('Transition prompt exceeds context; no truncation')
    return {'id':identifier,'prompt':prompt}


def encode_example(item,tokenizer,context,limit):
    e=encode_prompt(item['id'],item['prompt'],tokenizer,context,limit)
    target=tokenizer.encode(' '+target_text(item['state'],item['answer']))+[tokenizer.enc.encode_single_token('<|reserved_1|>')]
    if len(target)>limit:raise ValueError('Transition target exceeds generation budget')
    full=e['prompt']+target
    return dict(e,x=full[:-1],y=[-1]*(len(e['prompt'])-1)+target)


def parse(text,names,rooms):
    match=re.fullmatch(r'([A-Za-z]+) ([A-Za-z]+) ([A-Za-z]+)\nAnswer: ([A-Za-z]+)',text.strip())
    if match is None:return None
    a,b,obj,answer=match.groups()
    locations=(*rooms,'unknown')
    if a not in locations or b not in locations or obj not in (*locations,*names[:2]) or answer not in locations:
        return None
    return {'state':[a,b,obj],'answer':answer}


def rollout(rows,vocabulary,generate):
    """generate(items) receives only ID and prompt. No events metadata or gold state."""
    names={r['id']:columns(r) for r in rows}
    observations={r['id']:r['story'].splitlines() for r in rows}
    if any(len(v)!=5 for v in observations.values()):raise ValueError('Requires five observed events')
    histories={r['id']:[] for r in rows}
    previous={r['id']:['unknown']*3 for r in rows}
    for step in range(5):
        items=[{'id':k,'prompt_text':prompt_text(names[k],v,observations[k][step])} for k,v in previous.items()]
        if not items:break
        raw=generate(items)
        if set(raw)!=set(previous):raise ValueError('Missing or extra generated transition')
        next_previous={}
        for k,v in previous.items():
            parsed=parse(raw[k],names[k],vocabulary['rooms'])
            histories[k].append({'step':step+1,'previous':v,'event':observations[k][step],'generated':raw[k]})
            if parsed is not None:next_previous[k]=parsed['state']
        previous=next_previous
    return histories


def evaluate_rollout(rows,predictions,vocabulary):
    if set(predictions)!={r['id'] for r in rows}:raise ValueError('Exactly one rollout per story required')
    answers={};states={}
    for r in rows:
        names=columns(r);previous=['unknown']*3;parsed=[];history=predictions[r['id']]
        if not 1<=len(history)<=5:raise ValueError('Invalid rollout length')
        for i,h in enumerate(history):
            if h['step']!=i+1 or h['previous']!=previous or h['event']!=r['story'].splitlines()[i]:
                raise ValueError('Rollout did not use its own prior state and observed event')
            p=parse(h['generated'],names,vocabulary['rooms']);parsed.append(p)
            if p is None:
                if i!=len(history)-1:raise ValueError('Invalid state was silently repaired')
                break
            previous=p['state']
        if len(parsed)<5 and parsed[-1] is not None:raise ValueError('Valid rollout stopped prematurely')
        states[r['id']]=parsed+[None]*(5-len(parsed))
        answers[r['id']]=parsed[-1]['answer'] if len(parsed)==5 and parsed[-1] else ''
    result={'final_answer':score(rows,answers),'pairs':summarize(rows,answers),'state':{}}
    for cat in ['overall']+sorted({r['category'] for r in rows}):
        group=rows if cat=='overall' else [r for r in rows if r['category']==cat]
        c={'count':len(group),'completed':0,'all_states_correct':0,'all_states_and_final_answer_correct':0,
           'all_updates_and_answers_correct':0,'step_correct':[0]*5,'first_error_step':{str(i):0 for i in range(1,6)}}
        for r in group:
            expected=transitions(r,vocabulary);actual=states[r['id']]
            matches=[p is not None and p['state']==t['state'] for p,t in zip(actual,expected)]
            c['completed']+=all(p is not None for p in actual)
            c['all_states_correct']+=all(matches)
            c['all_states_and_final_answer_correct']+=all(matches) and answers[r['id']]==r['answer']
            c['all_updates_and_answers_correct']+=all(matches) and all(p['answer']==t['answer'] for p,t in zip(actual,expected))
            for i,v in enumerate(matches):c['step_correct'][i]+=v
            if not all(matches):c['first_error_step'][str(matches.index(False)+1)]+=1
        result['state'][cat]=c
    return result


def evaluate_single(items,predictions,vocabulary,training_keys):
    if set(predictions)!={t['id'] for t in items}:raise ValueError('Transition prediction IDs differ')
    groups={}
    for t in items:
        p=parse(predictions[t['id']],t['columns'],vocabulary['rooms'])
        for label in ['overall',t['category'],f"step_{t['step']}",'seen_input' if t['transition_key'] in training_keys else 'unseen_input']:
            c=groups.setdefault(label,{'count':0,'valid':0,'state_correct':0,'answer_correct':0,'both_correct':0})
            c['count']+=1;c['valid']+=p is not None
            c['state_correct']+=p is not None and p['state']==t['state']
            c['answer_correct']+=p is not None and p['answer']==t['answer']
            c['both_correct']+=p is not None and p['state']==t['state'] and p['answer']==t['answer']
    return groups
