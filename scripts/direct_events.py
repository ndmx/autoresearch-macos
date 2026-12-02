"""Direct model event output with rejection-only validation for controlled prose."""
import json,re
from model_tools import require,fields
SYSTEM='Extract exactly one event from the sentence. Return only a JSON object with exactly action, subject, target. Actions: move (person to room), place (initial object location), pick_up (person takes object), drop (person drops object). Copy the declared names exactly. Do not return an option number, commentary or invented events.'

def messages(sentence,entities):
    return [dict(role='system',content=SYSTEM),dict(role='user',content=json.dumps(dict(sentence=sentence,**entities)))]

def parse_event(text,entities):
    event=json.loads(text);fields(event,['action','subject','target'])
    require(all(isinstance(v,str) for v in event.values()),'Event values must be strings')
    a,s,t=event['action'],event['subject'],event['target']
    allowed={'move':('people','rooms'),'place':('objects','rooms'),'pick_up':('people','objects'),'drop':('people','objects')}
    require(a in allowed,'Unknown action');x,y=allowed[a]
    require(s in entities[x] and t in entities[y],'Undeclared entity or wrong role')
    return event

def sentence_event(sentence,entities):
    # Anchored and escaped: supports exactly four documented sentence forms.
    def choices(key):return '(?:'+'|'.join(re.escape(x) for x in sorted(entities[key],key=len,reverse=True))+')'
    p,o,r=choices('people'),choices('objects'),choices('rooms')
    patterns=[('move',f'({p}) moves to the ({r})\\.'),('place',f'The ({o}) is in the ({r})\\.'),('pick_up',f'({p}) picks up the ({o})\\.'),('drop',f'({p}) drops the ({o})\\.')]
    found=[]
    for action,pattern in patterns:
        match=re.fullmatch(pattern,sentence)
        if match:found.append(dict(action=action,subject=match[1],target=match[2]))
    require(len(found)==1,'Unsupported or ambiguous sentence grammar')
    return found[0]

def validate_sentence(sentence,event,entities):
    expected=sentence_event(sentence,entities)
    mismatch=[k for k in expected if expected[k]!=event.get(k)]
    return dict(valid=not mismatch,mismatched_fields=mismatch)

def run_direct(task,generate,box):
    require(set(task)=={'people','rooms','objects','sentences','question_object'},'Unexpected task fields')
    require(task['question_object'] in task['objects'],'Unknown question object')
    require(isinstance(task['sentences'],list) and 1<=len(task['sentences'])<=32,'Invalid sentence list')
    entities={k:task[k] for k in ['people','rooms','objects']};box.register_task(json.dumps(task,sort_keys=True));trace=[]
    init=box.dispatch(dict(tool='world_state',arguments=dict(action='init',**entities)))
    if not init['ok']:return dict(status='initialization_failed',answer=None,trace=trace,error=init)
    for i,sentence in enumerate(task['sentences']):
        # Check supported input before generation; never expose the parsed event.
        try:sentence_event(sentence,entities)
        except ValueError:return dict(status='unsupported_sentence',answer=None,trace=trace)
        text=generate(messages(sentence,entities));entry=dict(step=i,sentence=sentence,text=text);trace.append(entry)
        try:event=parse_event(text,entities)
        except (ValueError,TypeError,KeyError) as e:return dict(status='invalid_event',answer=None,trace=trace,error=str(e))
        entry['event']=event;entry['validation']=validate_sentence(sentence,event,entities)
        if not entry['validation']['valid']:return dict(status='sentence_mismatch',answer=None,trace=trace)
        response=box.dispatch(dict(tool='world_state',arguments=dict(action='apply',events=[event])));entry['response']=response
        if not response['ok']:return dict(status='illegal_event',answer=None,trace=trace)
    return dict(status='completed',answer=response['result']['locations'][task['question_object']],source='simulator_from_validated_model_events',trace=trace)
