"""Caller-selected original answers or trained tool proposals; no model router."""
from model_tools import fields,require
from tracker_service import GenerationError
from tool_learning import initial_messages,parse_action
from combined_tools import render_value

QUESTIONS=dict(entity='Which declared person or object do you mean?',operation='What calculation or query should I perform?',time='Which event step do you mean?')

def validate_request(request):
    fields(request,['mode','prompt'],['tool'])
    require(request['mode'] in ('ordinary','tool'),'Choose ordinary or tool mode')
    require(isinstance(request['prompt'],str) and 0<len(request['prompt'])<=2000,'Expected a nonempty prompt up to2000characters')
    if request['mode']=='ordinary':require('tool' not in request,'Ordinary mode does not take a tool')
    else:require(request.get('tool') in ('calculator','history'),'Select calculator or history')
    return request

def missing_field(action):
    args=action['arguments'];tool=action['tool']
    if tool=='calculator':
        fields(args,[],['expression'])
        return 'operation' if args.get('expression') in (None,'') else None
    fields(args,[],['kind','entity','at_step','before_step','before_person'])
    if args.get('kind') in (None,''):return 'operation'
    if args.get('entity') in (None,''):return 'entity'
    if args.get('kind')=='previous_holder' and args.get('before_person') in (None,''):return 'entity'
    if any(k in args and args[k] is None for k in ('at_step','before_step')):return 'time'
    return None

def run_explicit(request,context,original,specialist,tools):
    validate_request(request);trace=[]
    try:
        if request['mode']=='ordinary':
            answer=original([dict(role='user',content=request['prompt'])])
            return dict(status='completed',answer=answer,trace=trace,source='original_adapter')
        text=specialist(initial_messages(request['prompt'],context))
        try:
            action=parse_action(text)
            if 'clarify' in action:return dict(status='completed',**action,trace=trace,source='model_clarification')
            require(action.get('tool')==request['tool'],'Model must propose the caller-selected tool')
            missing=missing_field(action)
            if missing:return dict(status='completed',clarify=dict(field=missing,question=QUESTIONS[missing]),trace=trace,proposed=action,source='host_schema_clarification')
        except (ValueError,TypeError,KeyError) as exc:return dict(status='invalid_proposal',error=str(exc),text=text,trace=trace)
        result=tools.dispatch(action);trace.append(dict(action=action,result=result))
        if not result['ok']:return dict(status='tool_error',trace=trace)
        return dict(status='completed',answer=render_value(result),trace=trace,source='host_rendered_tool_value')
    except GenerationError as exc:return dict(status='generation_failed',error=str(exc),trace=trace)
