"""Fresh paired worlds for frozen-adapter combination; no training export."""
import json
from model_tools import ROOT,calculate
from direct_events import sentence_event
from tracker_journal import run_journal
from tool_learning import BoundTools
from run_support import atomic_json,file_digest

def fixture(label,variant,directory):
    a,b=f'{label} Vale',f'{label} Reed';rooms=[f'{label} court',f'{label} loft'];o,u=f'{label} ring',f'{label} disk'
    p,q=(a,b) if variant==0 else (b,a);r,s=rooms if variant==0 else rooms[::-1]
    sentences=[f'{p} moves to the {r}.',f'{q} moves to the {r}.',f'The {o} is in the {r}.',f'{p} picks up the {o}.',f'{p} moves to the {s}.',f'{p} drops the {o}.',f'{q} moves to the {s}.',f'{q} picks up the {o}.',f'{q} moves to the {r}.',f'{q} drops the {o}.' if not variant else f'{q} moves to the {s}.']
    task=dict(people=[a,b],rooms=rooms,objects=[o,u],sentences=sentences);events=iter(sentence_event(x,task) for x in sentences);path=directory/f'{label}-{variant}.json'
    out=run_journal(task,lambda _:json.dumps(next(events)),path,dict(source='gold_fixture_not_model'));assert out['status']=='completed'
    context={k:task[k] for k in ('people','rooms','objects')};context['committed_steps']=10
    return task,str(path.relative_to(ROOT)),context

def independent_history(task,query):
    from model_tools import World,Event
    world=World(tuple(task['people']),tuple(task['rooms']),tuple(task['objects']))
    step=query.get('before_step',len(task['sentences'])+1)-1 if 'before_step' in query else query.get('at_step',len(task['sentences']))
    events=[sentence_event(s,task) for s in task['sentences'][:step]]
    for e in events:world.apply(Event(**e))
    entity=query['entity']
    if query['kind']=='location':return world.location(entity)
    if query['kind']=='holder':return world.holders.get(entity,'unheld' if entity in world.object_rooms else 'unknown')
    pickups=[e['subject'] for e in events if e['action']=='pick_up' and e['target']==entity];person=query['before_person']
    indexes=[i for i,p in enumerate(pickups) if p==person]
    if not indexes:return 'unknown'
    return next((p for p in reversed(pickups[:indexes[-1]]) if p!=person),'unknown')

def build():
    data=ROOT/'data/explicit-modes-v1';data.mkdir(exist_ok=False);directory=data/'fixtures';directory.mkdir();rows=[]
    def add(category,question,expected,**kw):rows.append(dict(id=f'explicit-{len(rows):03}',category=category,question=question,expected=expected,**kw))
    for i in range(8):
        a,b=431+i,57+i;k=i%4;expr=[f'{a}+{b}',f'{a}*{b}',f'{a}-{b}',f'({a}+{b})/2'][k]
        question=[f'What is {a} plus {b}?',f'Calculate {a} times {b}.',f'Subtract {b} from {a}.',f'What is half the sum of {a} and {b}?'][k]
        add('calculator',question,calculate(expr)['value'],request=dict(tool='calculator',arguments=dict(expression=expr)))
    for i in range(8):
        for variant in range(2):
            task,journal,context=fixture(f'Mode{i}',variant,directory);a,b=task['people'];o,u=task['objects']
            query=[dict(kind='location',entity=o),dict(kind='holder',entity=o),dict(kind='location',entity=o,at_step=5),dict(kind='holder',entity=o,at_step=4),dict(kind='location',entity=b,before_step=7),dict(kind='previous_holder',entity=o,before_person=b),dict(kind='location',entity=u),dict(kind='holder',entity=u)][i]
            question=[f'Where is the {o} now?',f'Who holds the {o} now?',f'Where was the {o} after step 5?',f'Who held the {o} after step 4?',f'Where was {b} immediately before step 7?',f'Who was the previous distinct known holder of the {o} before {b} picked it up?',f'Where is the {u}?',f'Who holds the {u}?'][i]
            req=dict(tool='history',arguments=query);result=BoundTools(task,ROOT/journal).dispatch(req);assert result['ok'];v=result['result'];expected=v['status'] if v['status'] in ('unknown','unheld') else v['value']
            add('history',question,expected,request=req,task=task,journal=journal,context=context,pair=i,variant=variant)
    for i,w in enumerate(['acorn','canyon','clover','granite','hazel','moss','ochre','petal']):
        word=w+str(60+i);add('no_tool',f'Repeat only this text exactly: {word}',word)
    for i in range(8):
        k=i%3;field=['entity','operation','time'][k]
        task,journal,context=fixture(f'AmbiguousMode{i}',i%2,directory);obj=task['objects'][0]
        question=[f'Where is it? No prior conversation identifies the referent. Request Mode{i}.',f'I have the numbers {531+i} and {151+i}. Give the result, but I have not specified the operation.',f'Where was the {obj} at that earlier step? I have not specified which step.'][k]
        if k==1:add('clarify',question,field)
        else:add('clarify',question,field,task=task,journal=journal,context=context)
    old=ROOT/'data/tool-learning-v1';m=json.loads((old/'manifest.json').read_text())
    for n in ['train_cases.json','eval.json','retention.json','regression.json']:assert file_digest(old/n)==m['files'][n]
    past=[r for n in ['train_cases.json','eval.json'] for r in json.loads((old/n).read_text())];assert not {x['question'] for x in rows}&{x['question'] for x in past}
    for r in rows:
        r['request_input']=dict(mode='ordinary',prompt=r['question']) if r['category']=='no_tool' else dict(mode='tool',tool=('calculator' if r['category']=='calculator' or (r['category']=='clarify' and r['expected']=='operation') else 'history'),prompt=r['question'])
        if r['category']=='history':assert independent_history(r['task'],r['request']['arguments'])==r['expected']
    earlier=json.loads((ROOT/'data/combined-tools-v1/eval.json').read_text());assert not {r['question'] for r in rows}&{r['question'] for r in earlier}
    assert len(rows)==40
    for pair in range(8):
        a,b=[r for r in rows if r.get('pair')==pair];assert a['question']==b['question'] and a['context']==b['context'] and a['task']!=b['task']
    for name,content in [('eval',rows),('retention',json.loads((old/'retention.json').read_text())),('regression',json.loads((old/'regression.json').read_text()))]:atomic_json(data/(name+'.json'),content)
    atomic_json(data/'manifest.json',dict(protocol_sha256=file_digest(ROOT/'docs/EXPLICIT_MODES_PROTOCOL.md'),files={str(p.relative_to(data)):file_digest(p) for p in data.rglob('*.json')},source='gold simulator fixtures; no training',eval_training_allowed=False))
    print('Built',len(rows),'fresh tasks; no overlapping prior questions')
if __name__=='__main__':build()
