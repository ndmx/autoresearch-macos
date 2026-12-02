"""Read-only historical answers from a validated committed event prefix."""
from pathlib import Path
from tracker_service import validate_task,strict_json,run_story,answer_queries
from tracker_journal import digest
from model_tools import require,fields,World,Event


def load_prefix(task,journal):
    task=validate_task(task);path=Path(journal)
    require(path.stat().st_size<=4_000_000,'Journal too large')
    envelope=strict_json(path.read_text(),max_chars=4_000_000)
    fields(envelope,['payload','sha256']);saved=envelope['payload']
    require(isinstance(saved,dict) and digest(saved)==envelope['sha256'],'Journal checksum mismatch')
    require(saved.get('format')==1 and saved.get('task_sha256')==digest(task),'Journal task mismatch')
    entries=saved.get('entries');require(isinstance(entries,list) and len(entries)<=len(task['sentences']),'Invalid prefix')
    if entries:
        iterator=iter(entries)
        result=run_story(dict(task,sentences=task['sentences'][:len(entries)]),lambda _:next(iterator)['text'])
        require(result['status']=='completed' and result['entries']==entries,'Invalid recorded event prefix')
    return task,entries


def query_history(task,journal,query):
    task,entries=load_prefix(task,journal)
    fields(query,['kind','entity'],['at_step','before_step','before_person'])
    require(not ('at_step' in query and 'before_step' in query),'Choose at_step or before_step')
    kind,entity=query['kind'],query['entity'];require(kind in ('location','holder','previous_holder'),'Unknown history query')
    people,objects=task['people'],task['objects']
    require(entity in (people+objects if kind=='location' else objects),'Undeclared query entity or unsupported role')
    if 'before_step' in query:
        n=query['before_step'];require(type(n) is int and 1<=n<=len(task['sentences'])+1,'Invalid before_step');step=n-1
    else:step=query.get('at_step',len(entries))
    require(type(step) is int and 0<=step<=len(entries),'Cannot query beyond committed prefix')
    prefix=entries[:step];world=World(tuple(people),tuple(task['rooms']),tuple(objects))
    for entry in prefix:world.apply(Event(**entry['event']))
    if kind=='previous_holder':
        person=query.get('before_person');require(person in people,'previous_holder requires declared before_person')
        pickups=[e for e in prefix if e['event']['action']=='pick_up' and e['event']['target']==entity]
        positions=[i for i,e in enumerate(pickups) if e['event']['subject']==person]
        previous=None;latest=None
        if positions:
            latest=pickups[positions[-1]]
            previous=next((e for e in reversed(pickups[:positions[-1]]) if e['event']['subject']!=person),None)
        refs=[dict(step=e['step'],sentence=e['sentence']) for e in [previous,latest] if e]
        result=dict(kind=kind,entity=entity,before_person=person,value=previous['event']['subject'] if previous else None,status='known' if previous else 'unknown',reason='observed_previous_distinct_holder' if previous else ('no_previous_known_holder' if latest else 'requested_pickup_not_observed'),evidence=refs)
    else:
        require('before_person' not in query,'before_person only applies to previous_holder')
        result=answer_queries(dict(task,queries=[dict(kind=kind,entity=entity)]),prefix,world)[0]
    result.update(at_step=step,committed_steps=len(entries),full_story_complete=len(entries)==len(task['sentences']),source='validated_journal_replay')
    return result

class HistoryTool:
    """Host binds task/journal; model arguments cannot select arbitrary files."""
    def __init__(self,task,journal):
        self.task=validate_task(task);self.journal=Path(journal)
    def dispatch(self,request):
        try:
            fields(request,['tool','arguments']);require(request['tool']=='history','Unknown bound tool')
            result=query_history(self.task,self.journal,request['arguments'])
            return dict(ok=True,source='validated_journal_replay',result=result)
        except (ValueError,TypeError,KeyError,OSError) as exc:
            return dict(ok=False,source='tool_error',error=str(exc))
