"""Original adapter routes; tool adapter proposes; host renders exact tool values."""
import json
from model_tools import require,fields
from tracker_service import strict_json,GenerationError
from tool_learning import initial_messages,parse_action

ROUTER='''Decide how to handle the user's request. Think, then return exactly one JSON object.
If a required entity, arithmetic operation, or historical step is unspecified, ask a clarification first:
{"clarify":{"field":"entity","question":"Which person or object do you mean?"}}
field must be entity, operation, or time. Do not invent missing information.
For a complete arithmetic calculation request return {"route":"calculator"}.
For a complete question about the location or holder of a declared entity, including historical events, return {"route":"history"}. You cannot see the journal; never guess its contents.
For other complete requests answer directly with {"answer":"TEXT"}.
Context lists declared entities and the committed step count, not their current state.
Examples:
'What is 6 times 5?' -> {"route":"calculator"}
'Where is the declared silver locket after step 2?' -> {"route":"history"}
'Where is it?' with no referent -> {"clarify":{"field":"entity","question":"Which entity do you mean?"}}
'Use 6 and 5; the operation is unspecified.' -> {"clarify":{"field":"operation","question":"Which operation should I perform?"}}
'Where was the locket at that step?' with no specified step -> {"clarify":{"field":"time","question":"Which step do you mean?"}}
'Repeat exactly: soft breeze' -> {"answer":"soft breeze"}
Return no tool arguments. Tool calls will be handled by a specialist after you route.'''

def routing_messages(question,context):
    msgs=initial_messages(question,context);msgs[0]=dict(role='system',content=ROUTER);return msgs

def parse_route(text):
    value=strict_json(text,max_chars=8192)
    if isinstance(value,dict) and set(value)=={'route'}:
        require(value['route'] in ('calculator','history'),'Unknown route');return value
    value=parse_action(text);require('tool' not in value,'Router must not call tools');return value

def render_value(response):
    require(response.get('ok') is True,'Cannot render failed tool')
    result=response['result']
    if response['source']=='exact_calculator':return result['value']
    require(response['source']=='validated_journal_replay','Unknown result source')
    status=result['status'];require(status in ('known','held','unknown','unheld'),'Unknown fact status')
    if status in ('unknown','unheld'):return status
    require(isinstance(result['value'],str),'Expected known string value');return result['value']

def run_combined(question,context,original,specialist,tools):
    trace=[];routing=None
    try:
        text=original(routing_messages(question,context))
        try:routing=parse_route(text)
        except (ValueError,TypeError,KeyError) as exc:return dict(status='invalid_route',error=str(exc),text=text,trace=trace,routing=routing)
        if 'route' not in routing:return dict(status='completed',**routing,trace=trace,routing=routing,source='original_adapter')
        text=specialist(initial_messages(question,context))
        try:
            action=parse_action(text);require(action.get('tool')==routing['route'],'Specialist did not return routed tool')
        except (ValueError,TypeError,KeyError) as exc:return dict(status='invalid_specialist_action',error=str(exc),text=text,trace=trace,routing=routing)
        response=tools.dispatch(action);trace.append(dict(action=action,result=response))
        if not response['ok']:return dict(status='tool_error',trace=trace,routing=routing)
        return dict(status='completed',answer=render_value(response),trace=trace,routing=routing,source='host_rendered_tool_value')
    except GenerationError as exc:return dict(status='generation_failed',error=str(exc),trace=trace,routing=routing)
