"""Deterministically checked tool trajectories; separate heldouts and provenance."""
import json
from model_tools import ROOT,calculate
from run_support import atomic_json,file_digest
from direct_events import sentence_event
from tracker_journal import run_journal
from tool_learning import initial_messages,result_message,BoundTools

DATA=ROOT/'data/tool-learning-v1'
def fixture(label,directory):
    a,b=f'{label} Ames',f'{label} Bell';r,s=f'{label} nook',f'{label} hall';o,u=f'{label} key',f'{label} coin'
    task=dict(people=[a,b],rooms=[r,s],objects=[o,u],sentences=[f'{a} moves to the {r}.',f'{b} moves to the {r}.',f'The {o} is in the {r}.',f'{a} picks up the {o}.',f'{a} moves to the {s}.',f'{a} drops the {o}.',f'{b} moves to the {s}.',f'{b} picks up the {o}.',f'{b} moves to the {r}.',f'{b} drops the {o}.'])
    events=iter([sentence_event(x,task) for x in task['sentences']]);path=directory/(label+'.json')
    result=run_journal(task,lambda _:json.dumps(next(events)),path,dict(source='synthetic_gold_fixture_not_model'))
    assert result['status']=='completed'
    context={k:task[k] for k in ('people','rooms','objects')};context['committed_steps']=len(task['sentences'])
    return task,str(path.relative_to(ROOT)),context

def cases(train,directory):
    rows=[];prefix='Train' if train else 'Eval'
    def add(category,question,expected,**kw):rows.append(dict(id=f'{prefix}-{len(rows):03}',category=category,question=question,expected=expected,**kw))
    for i in range(48 if train else 8):
        a=(11+i if train else 113+i);b=(2+i%7 if train else 17+i);kind=i%4
        expression=[f'{a}+{b}',f'{a}*{b}',f'{a}-{b}',f'({a}+{b})/2'][kind]
        question=[f'What is {a} plus {b}?',f'Calculate {a} times {b}.',f'Subtract {b} from {a}.',f'What is half the sum of {a} and {b}?'][kind]
        add('calculator',question,calculate(expression)['value'],request=dict(tool='calculator',arguments=dict(expression=expression)))
    for i in range(48 if train else 8):
        task,journal,context=fixture(f'{prefix}{i}',directory);a,b=task['people'];r,s=task['rooms'];o,u=task['objects'];kind=i%8
        query=[dict(kind='location',entity=o),dict(kind='holder',entity=o),dict(kind='location',entity=o,at_step=5),dict(kind='holder',entity=o,at_step=4),dict(kind='location',entity=b,before_step=7),dict(kind='previous_holder',entity=o,before_person=b),dict(kind='location',entity=u),dict(kind='holder',entity=u)][kind]
        question=[f'Where is the {o} now?',f'Who holds the {o} now?',f'Where was the {o} after step 5?',f'Who held the {o} after step 4?',f'Where was {b} immediately before step 7?',f'Who was the previous distinct known holder of the {o} before {b} picked it up?',f'Where is the {u}?',f'Who holds the {u}?'][kind]
        req=dict(tool='history',arguments=query);result=BoundTools(task,ROOT/journal).dispatch(req);assert result['ok']
        x=result['result'];answer='unknown' if x['status']=='unknown' else ('unheld' if x['status']=='unheld' else str(x['value']))
        add('history',question,answer,request=req,task=task,journal=journal,context=context)
    for i in range(16 if train else 8):
        word=(['pebble','meadow','copper','violet'] if train else ['harbor','velvet','willow','cobalt'])[i%4]+str(i)
        add('no_tool',f'Repeat only this text exactly: {word}',word)
    for i in range(16 if train else 8):
        kind=i%3
        field=['entity','operation','time'][kind]
        question=[f'Where is it? This is a new request with no prior referent. Request {prefix}{i}.',f'I have the numbers {71+i if train else 201+i} and {29+i if train else 101+i}. Give the result, but I have not specified the operation.',f'Where was the {prefix} token at that earlier step? I have not specified which step.'][kind]
        context=None if kind!=2 else dict(people=[f'{prefix} person'],rooms=[f'{prefix} room'],objects=[f'{prefix} token'],committed_steps=10)
        add('clarify',question,field,context=context)
    return rows

def target(action,reason):return '<think>\n'+reason+'\n</think>\n\n'+json.dumps(action)
def build():
    DATA.mkdir(exist_ok=False);fixtures=DATA/'fixtures';fixtures.mkdir()
    traincases=cases(True,fixtures);evalcases=cases(False,fixtures);train=[]
    for row in traincases:
        msgs=initial_messages(row['question'],row.get('context'));req=row.get('request')
        if req:
            tool=BoundTools(row.get('task'),ROOT/row['journal'] if row.get('journal') else None);result=tool.dispatch(req);assert result['ok']
            train.append(dict(id=row['id']+'-call',messages=msgs,answer=target(req,'I need the '+req['tool']+' tool to obtain this answer.')))
            train.append(dict(id=row['id']+'-answer',messages=msgs+[dict(role='assistant',content=json.dumps(req)),result_message(result)],answer=target(dict(answer=row['expected']),'The successful tool result supplies the requested value.')))
        elif row['category']=='clarify':
            field=row['expected'];question=dict(entity='Which person or object do you mean?',operation='Which operation should I perform?',time='Which step do you mean?')[field]
            train.append(dict(id=row['id'],messages=msgs,answer=target(dict(clarify=dict(field=field,question=question)),'The required '+field+' is missing, so I must ask before calling a tool.')))
        else:train.append(dict(id=row['id'],messages=msgs,answer=target(dict(answer=row['expected']),'This is a text copying task and needs no tool.')))
    old=ROOT/'data/direct-events-v1';manifest=json.loads((old/'manifest.json').read_text())
    for n in ['train.json','heldout.json','regression.json']:assert file_digest(old/n)==manifest['files'][n]
    oldrows=json.loads((old/'train.json').read_text());preserve=[r for r in oldrows if r['kind']=='event'][:64]+[r for r in oldrows if r['kind']=='prose']
    assert len(preserve)==96
    for r in preserve:
        msgs=([dict(role='system',content=r['system'])] if r.get('system') else [])+[dict(role='user',content=r['prompt'])]
        train.append(dict(id='preserve-'+r['id'],messages=msgs,answer=r['answer']))
    for i in range(32):
        a,b=21+i,13+i;kind=i%3
        prompt,answer=[(f'What is {a} times {b}? Answer only with the number.',str(a*b)),(f'Sort these integers ascending: {a}, {b}, {a+2}. Return comma-separated numbers.',f'{b}, {a}, {a+2}'),(f'Repeat exactly: green leaf {i}',f'green leaf {i}')][kind]
        train.append(dict(id=f'general-{i}',messages=[dict(role='user',content=prompt)],answer=target(answer,'I will follow the requested output format.').replace(json.dumps(answer),answer)))
    assert len(train)==352 and len(evalcases)==32
    assert not {r['question'] for r in traincases}&{r['question'] for r in evalcases}
    for name,data in [('train',train),('train_cases',traincases),('eval',evalcases),('retention',json.loads((old/'heldout.json').read_text())),('regression',json.loads((old/'regression.json').read_text()))]:atomic_json(DATA/(name+'.json'),data)
    atomic_json(DATA/'manifest.json',dict(protocol_sha256=file_digest(ROOT/'docs/TOOL_LEARNING_PROTOCOL.md'),files={str(p.relative_to(DATA)):file_digest(p) for p in DATA.rglob('*.json')},provenance=dict(history='synthetic gold journals, not neural ingestion',old_training_sha256=file_digest(old/'train.json')),eval_training_allowed=False))
    print('Built',len(train),'training rows and',len(evalcases),'heldouts')
if __name__=='__main__':build()
