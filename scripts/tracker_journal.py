"""Atomic event journals with exclusive writers and validated replay.

The digest detects accidental corruption; it is not authentication against an
attacker who can rewrite local files. Replayed text must still match the task.
"""
from contextlib import contextmanager
import fcntl,hashlib,json
from pathlib import Path
from model_tools import require
from run_support import atomic_json
from tracker_service import validate_task,run_story,strict_json


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

@contextmanager
def exclusive(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.with_suffix(path.suffix+'.lock').open('a') as handle:
        try:fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc:raise ValueError('Journal already in use') from exc
        try:yield
        finally:fcntl.flock(handle,fcntl.LOCK_UN)

def run_journal(task,generate,path,identity,*,pause_after=None,token_usage=None,restore_usage=None):
    task=validate_task(task);path=Path(path)
    require(isinstance(identity,dict) and identity,'Missing implementation/model identity')
    with exclusive(path):
        if path.exists():
            require(path.stat().st_size<=4_000_000,'Journal too large')
            stored=strict_json(path.read_text(),max_chars=4_000_000)
            require(isinstance(stored,dict) and set(stored)=={'payload','sha256'},'Invalid journal envelope')
            saved=stored['payload'];require(digest(saved)==stored['sha256'],'Journal checksum mismatch')
            require(saved.get('format')==1 and saved.get('task_sha256')==digest(task) and saved.get('identity')==identity,'Journal task/model/implementation mismatch')
            require(saved.get('status') in ('running','paused','completed'),'Rejected attempt cannot be automatically retried')
            require(isinstance(saved.get('entries'),list) and len(saved['entries'])<=len(task['sentences']),'Invalid saved prefix')
        else:
            saved=dict(format=1,task_sha256=digest(task),identity=identity,status='running',entries=[],tokens_consumed=0)
        prefix=list(saved['entries']);cursor=0;new_calls=0
        def persist():atomic_json(path,dict(payload=saved,sha256=digest(saved)))
        # Validate the entire saved prefix before invoking the model at all.
        def replay_only(_):
            nonlocal cursor
            require(cursor<len(prefix),'Missing saved event')
            text=prefix[cursor]['text'];cursor+=1;return text
        if prefix:
            partial=dict(task,sentences=task['sentences'][:len(prefix)])
            check=run_story(partial,replay_only)
            require(check['status']=='completed' and check['entries']==prefix,'Saved event does not faithfully match task')
        require(type(saved.get('tokens_consumed')) is int and 0<=saved['tokens_consumed']<=40960,'Invalid saved token budget')
        if restore_usage is not None:restore_usage(saved['tokens_consumed'])
        cursor=0
        if saved['status']=='completed':require(len(prefix)==len(task['sentences']),'Incomplete completed journal')
        persist()
        def callback(msgs):
            nonlocal cursor,new_calls
            if cursor<len(prefix):
                text=prefix[cursor]['text'];cursor+=1;return text
            new_calls+=1;return generate(msgs)
        def commit(entry):
            if entry['step']<=len(prefix):return
            saved['entries'].append(entry);saved['status']='running'
            if token_usage is not None:saved['tokens_consumed']=token_usage()
            persist()
        result=run_story(task,callback,on_commit=commit,pause_after=pause_after,start_count=len(prefix))
        saved['status']=result['status']
        if token_usage is not None:saved['tokens_consumed']=token_usage()
        if result['status'] not in ('completed','paused'):
            saved['failure']={k:result[k] for k in ['status','error','rejected'] if k in result}
        persist();result['reused_events']=len(prefix);result['new_model_calls']=new_calls
        return result
