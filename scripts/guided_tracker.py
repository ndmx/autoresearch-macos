"""Host-managed setup and validated event choices; model supplies interpretation only."""
import copy,hashlib,json,random
from model_tools import World,Event,require

def legal_events(box):
    saved=box.get('world');require(saved is not None,'Initialize first')
    world=World(tuple(saved['people']),tuple(saved['rooms']),tuple(saved['objects']))
    for event in saved['events']:world.apply(Event(**event))
    choices=[]
    for action,subjects,targets in [('move',world.people,world.rooms),('place',world.objects,world.rooms),('pick_up',world.people,world.objects),('drop',world.people,world.objects)]:
        for subject in subjects:
            for target in targets:
                event=dict(action=action,subject=subject,target=target)
                try:copy.deepcopy(world).apply(Event(**event))
                except ValueError:continue
                choices.append(event)
    return choices

def run_guided(task,generate,box):
    # No reference events/expected answers accepted: caller passes public input only.
    require(set(task)=={'people','rooms','objects','sentences','question_object'},'Unexpected task fields')
    for key in ['people','rooms','objects']:
        require(isinstance(task[key],list) and 1<=len(task[key])<=4,'Entity lists require 1..4 names')
    require(task['question_object'] in task['objects'],'Question must name a declared object')
    require(isinstance(task['sentences'],list) and 1<=len(task['sentences'])<=32,'Require 1..32 sentences')
    require(all(isinstance(s,str) and 0<len(s)<=500 for s in task['sentences']),'Invalid sentence')
    box.register_task(json.dumps(task,sort_keys=True));trace=[]
    init=box.dispatch(dict(tool='world_state',arguments=dict(action='init',**{k:task[k] for k in ['people','rooms','objects']})))
    if not init['ok']:return dict(status='initialization_failed',answer=None,source='no_answer',trace=trace,error=init)
    for step,sentence in enumerate(task['sentences']):
        choices=legal_events(box)
        # Shuffle independently of expected event and label.
        random.Random(int(hashlib.sha256((json.dumps(task,sort_keys=True)+str(step)).encode()).hexdigest(),16)).shuffle(choices)
        messages=[dict(role='system',content='Translate one story sentence into an event. move: person goes to room. place: initial location of object. pick_up: person takes object. drop: person leaves held object in room. Select the listed event that exactly matches the sentence, including every name. Return ONLY JSON {"choice":INDEX}. INDEX is the zero-based number of the matching option. If none matches, return {"choice":-1}. Do not solve the whole story or invent an event.'),dict(role='user',content=json.dumps(dict(sentence=sentence,options={str(i):e for i,e in enumerate(choices)})))]
        output=generate(messages);entry=dict(step=step,sentence=sentence,choices=choices,output=output);trace.append(entry)
        try:
            choice=json.loads(output)
            require(isinstance(choice,dict) and set(choice)=={'choice'} and type(choice['choice']) is int,'Expected integer choice')
            index=choice['choice']
            if index==-1:return dict(status='no_matching_event',answer=None,source='no_answer',trace=trace)
            require(0<=index<len(choices),'Choice out of range')
        except (ValueError,TypeError):return dict(status='invalid_choice',answer=None,source='no_answer',trace=trace)
        event=choices[index];entry['event']=event
        response=box.dispatch(dict(tool='world_state',arguments=dict(action='apply',events=[event])));entry['response']=response
        if not response['ok']:return dict(status='event_rejected',answer=None,source='no_answer',trace=trace)
    return dict(status='completed',answer=response['result']['locations'][task['question_object']],source='simulator_from_model_selected_events',trace=trace)
