"""Fixed development tasks and independent answer scoring; never used for training."""
import json,random,re
from fractions import Fraction
from model_tools import World,Event

def shortest_paths(edges,start,goal):
    # Exhaustive simple paths on six nodes: independent of tool BFS.
    found=[]
    def visit(path):
        if path[-1]==goal:found.append(path);return
        for a,b in sorted(edges):
            if a==path[-1] and b not in path:visit(path+[b])
    visit([start])
    if not found:return []
    n=min(map(len,found));return [p for p in found if len(p)==n]

def build():
    rng=random.Random(928601);rows=[]
    for i in range(20):
        a,b,c,d=[rng.randrange(13,199) for _ in range(4)]
        if i%2:expr=f'({a}*{b}-{c})/{d}';answer=Fraction(a*b-c,d)
        else:expr=f'({a}+{b})*{c}-{d}';answer=Fraction((a+b)*c-d)
        rows.append(dict(id=f'arithmetic-{i:02}',category='arithmetic',expression=expr,expected=str(answer),prompt=f'Calculate {expr}. Return an exact integer, decimal or fraction as your answer string.'))
    for i in range(20):
        person=['Nora','Iris','Omar','Asha','Jules'][i%5];other=['Theo','Ravi','Elena','Finn'][i//5]
        r,s,t=rng.sample(['kitchen','garden','hall','office','bedroom','pantry'],3)
        obj,obj2=rng.sample(['coin','cup','book','key','ball','pen'],2)
        events=[('move',person,r),('move',other,t),('place',obj,r),('place',obj2,t),('pick_up',person,obj),('move',person,s)]
        expected=s
        if i%4==0:events += [('drop',person,obj),('move',person,t)]
        elif i%4==1:events += [('move',person,t)];expected=t
        elif i%4==2:events += [('drop',person,obj),('move',other,s),('pick_up',other,obj),('move',other,r)];expected=r
        else:events += [('pick_up',other,obj2),('move',other,r)]
        w=World((person,other),(r,s,t),(obj,obj2));story=[]
        for e in events:story.append(w.apply(Event(*e)))
        assert w.location(obj)==expected
        rows.append(dict(id=f'tracking-{i:02}',category='tracking',expected=expected,events=[dict(action=a,subject=b,target=c) for a,b,c in events],people=[person,other],rooms=[r,s,t],objects=[obj,obj2],prompt=f'People: {person}, {other}. Rooms: {r}, {s}, {t}. Objects: {obj}, {obj2}. A carried object moves with its holder; a dropped object stays in its room. '+ ' '.join(story)+f' Where is the {obj}? Return only its room name as your answer string.'))
    for i in range(20):
        nodes=[f'{chr(65+i)}{j}' for j in range(6)];rng.shuffle(nodes);a,b,c,d,e,f=nodes
        edges={(a,b),(b,f),(a,c),(c,d),(d,f)}
        if i%3==0:edges|={(b,a),(d,c),(e,a)}
        elif i%3==1:edges|={(a,e),(e,f),(f,a)}
        else:edges|={(b,e),(e,d),(f,c)}
        edges=sorted(edges);paths=shortest_paths(edges,a,f);candidate=[a,c,d,f]
        rows.append(dict(id=f'route-{i:02}',category='route',edges=edges,start=a,goal=f,paths=paths,candidate=candidate,prompt=f'Directed roads: {json.dumps(edges)}. Start {a}; destination {f}. Proposed route: {json.dumps(candidate)}. Find a shortest route, correcting this proposal if needed. Return comma-separated node names as your answer string. If using a checker, check your repaired route before claiming it is verified.'))
    assert len({r['prompt'] for r in rows})==60
    return rows

def correct(row,answer):
    if not isinstance(answer,str):return False
    if row['category']=='arithmetic':
        if not re.fullmatch(r'[+-]?(?:\d+(?:\.\d+)?|\d+/[+-]?\d+)',answer.strip()):return False
        try:return Fraction(answer.strip())==Fraction(row['expected'])
        except (ValueError,ZeroDivisionError):return False
    if row['category']=='tracking':return answer.strip().lower()==row['expected']
    return [x.strip() for x in answer.split(',')] in row['paths']

def metrics(row,result):
    calls=[e for e in result['trace'] if e['kind']=='tool'];ok=[e for e in calls if e['response']['ok']]
    relevant={'arithmetic':'calculator','tracking':'world_state','route':'route'}[row['category']]
    successful=[e for e in ok if e['request']['tool']==relevant]
    rejected=any(e['response'].get('result',{}).get('valid') is False for e in successful)
    verified=any(e['request']['arguments'].get('mode')=='check' and e['response']['result'].get('valid') is True and ','.join(e['request']['arguments']['path'])==result.get('answer') for e in successful)
    return dict(correct=correct(row,result.get('answer')),calls=len(calls),invalid_calls=len(calls)-len(ok),selected_relevant=any(e['request'].get('tool')==relevant for e in calls if isinstance(e['request'],dict)),successful_relevant=bool(successful),rejection_seen=rejected,final_route_verified=verified)
