"""Six bounded local tools. Standard library only; no shell or network execution."""
import ast
import hashlib
import json
import re
import sqlite3
import sys
from collections import deque
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lessons.mini_world import World, Event


def require(ok, message):
    if not ok:
        raise ValueError(message)


def name(value):
    require(isinstance(value, str) and 0 < len(value) <= 80 and value.strip() == value, 'Expected a nonempty name up to80 characters')
    return value


def fields(args, required, optional=()):
    require(isinstance(args, dict), 'arguments must be an object')
    require(set(required) <= args.keys() and args.keys() <= set(required) | set(optional), 'Missing or unknown arguments')


def calculate(expression):
    require(isinstance(expression, str) and 0 < len(expression) <= 512, 'Expression length must be1..512')
    tree = ast.parse(expression, mode='eval')
    require(sum(1 for _ in ast.walk(tree)) <= 100, 'Expression too complex')
    def visit(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            literal = ast.get_source_segment(expression, n)
            require(len(literal) <= 64 and re.fullmatch(r'[0-9.eE+\-]+', literal), 'Decimal literals only, up to64 characters')
            # Bound scientific exponent before Fraction allocates large integers.
            if 'e' in literal.lower():
                require(abs(int(literal.lower().split('e')[1])) <= 100, 'Exponent too large')
            v = Fraction(literal)
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            v = visit(n.operand) * (-1 if isinstance(n.op, ast.USub) else 1)
        elif isinstance(n, ast.BinOp):
            a, b = visit(n.left), visit(n.right)
            if isinstance(n.op, ast.Add): v = a + b
            elif isinstance(n.op, ast.Sub): v = a - b
            elif isinstance(n.op, ast.Mult): v = a * b
            elif isinstance(n.op, ast.Div): v = a / b
            elif isinstance(n.op, ast.FloorDiv): v = Fraction(a // b)
            elif isinstance(n.op, ast.Mod): v = a % b
            elif isinstance(n.op, ast.Pow):
                require(b.denominator == 1 and abs(b) <= 12, 'Power must be an integer between-12 and12')
                v = a ** int(b)
            else: raise ValueError('Unsupported operator')
        else: raise ValueError('Only numbers and arithmetic operators allowed')
        require(v.numerator.bit_length() <= 4096 and v.denominator.bit_length() <= 4096, 'Result too large')
        return v
    v = visit(tree.body)
    return dict(value=str(v), numerator=str(v.numerator), denominator=str(v.denominator), exact=True)


def route(args):
    fields(args, ['mode', 'edges', 'start', 'goal'], ['path'])
    require(args['mode'] in ('check', 'solve'), 'mode must be check or solve')
    start, goal = name(args['start']), name(args['goal'])
    require(isinstance(args['edges'], list) and len(args['edges']) <= 512, 'At most512 edges')
    edges = set()
    for e in args['edges']:
        require(isinstance(e, list) and len(e) == 2, 'Each edge must be [from,to]')
        edges.add((name(e[0]), name(e[1])))
    nodes = {start, goal} | {n for e in edges for n in e}
    require(len(nodes) <= 128, 'At most128 nodes')
    adjacency = {n: [] for n in nodes}
    for a, b in sorted(edges): adjacency[a].append(b)
    queue, parent = deque([start]), {start: None}
    while queue and goal not in parent:
        node = queue.popleft()
        for nxt in adjacency[node]:
            if nxt not in parent: parent[nxt] = node; queue.append(nxt)
    shortest = None
    if goal in parent:
        shortest = [goal]
        while parent[shortest[-1]] is not None: shortest.append(parent[shortest[-1]])
        shortest.reverse()
    if args['mode'] == 'solve':
        require('path' not in args, 'solve does not accept a proposed path')
        return dict(reachable=shortest is not None, path=shortest, roads=None if shortest is None else len(shortest)-1)
    path = args.get('path')
    require(isinstance(path, list) and 0 < len(path) <= 256, 'check requires a nonempty path up to256 nodes')
    for n in path: name(n)
    errors = []
    if path[0] != start: errors.append(dict(code='wrong_start'))
    if path[-1] != goal: errors.append(dict(code='wrong_destination'))
    for i, edge in enumerate(zip(path, path[1:])):
        if edge not in edges: errors.append(dict(code='invalid_edge', index=i, edge=list(edge)))
    if shortest is None: errors.append(dict(code='unreachable'))
    elif not errors and len(path) != len(shortest): errors.append(dict(code='not_shortest'))
    # Feedback mode deliberately returns neither the solution nor shortest length.
    return dict(valid=not errors, errors=errors, proposed_roads=len(path)-1)


CATALOG = {
    'calculator': {'arguments': {'expression': 'decimal arithmetic string'}, 'effect': 'tool_solved'},
    'scratchpad': {'arguments': {'action': 'put|get|list|delete', 'key': 'name except list', 'value': 'JSON for put'}, 'effect': 'model_supplied_memory'},
    'world_state': {
        'description': 'Track people and objects through a story. Use this tool for object location questions, including carrying and dropping. It accepts structured events, not prose.',
        'operations': {
            'init': {'required': {'action': 'literal init', 'people': 'array of distinct person names', 'rooms': 'array of distinct room names', 'objects': 'array of distinct object names'}, 'purpose': 'First call in a new session; declares entities with unknown locations. Do not send events yet.'},
            'apply': {'required': {'action': 'literal apply', 'events': 'array of event objects in story order'}, 'purpose': 'Second call: send ALL story events in one batch. Each event has exactly action, subject, target.'},
            'query': {'required': {'action': 'literal query'}, 'purpose': 'Optional: read saved state. apply already returns the full state.'},
        },
        'event_rules': {
            'move': 'subject=person, target=room. Person moves; held objects follow.',
            'place': 'subject=object, target=room. Initial object location only; never use to move an already known object.',
            'pick_up': 'subject=person, target=object. Loose object must be in the same known room.',
            'drop': 'subject=person, target=object. Only its holder may drop it; it stays in that room after the person moves.',
        },
        'instructions': 'Copy entity names exactly. Encode each observation once, in order. Do not invent events or omit drops. After successful apply, read result.locations for the asked object, then reply with {"answer":"ROOM"}. Use unknown if that location is unknown. If a call fails, no part of its event batch is saved. Correct it before continuing. Do not reinitialize an existing world.',
        'example': [
            {'tool': 'world_state', 'arguments': {'action': 'init', 'people': ['Ada'], 'rooms': ['porch', 'shed'], 'objects': ['rope']}},
            {'tool': 'world_state', 'arguments': {'action': 'apply', 'events': [
                {'action': 'move', 'subject': 'Ada', 'target': 'porch'},
                {'action': 'place', 'subject': 'rope', 'target': 'porch'},
                {'action': 'pick_up', 'subject': 'Ada', 'target': 'rope'},
                {'action': 'move', 'subject': 'Ada', 'target': 'shed'},
                {'action': 'drop', 'subject': 'Ada', 'target': 'rope'},
                {'action': 'move', 'subject': 'Ada', 'target': 'porch'},
            ]}},
            {'answer': 'shed'},
        ],
        'effect': 'simulator; correctness depends on faithfully supplied events',
    },
    'route': {'arguments': {'mode': 'check|solve', 'edges': 'list of [from,to]', 'start': 'node', 'goal': 'node', 'path': 'Required ONLY for check: JSON array of node strings, e.g. ["A","B"]. OMIT for solve'}, 'effect': 'check=tool_feedback; solve=tool_solved', 'instructions': 'A check with valid=false rejects the proposed path. Propose a different path and check it before claiming verification. Solve takes only mode, edges, start, goal.'},
    'document_search': {'arguments': {'query': 'keywords', 'limit': 'optional1..5'}, 'effect': 'retrieved_evidence'},
    'failure_collector': {'arguments': {'prompt': 'task text', 'attempt': 'model output', 'category': 'error category'}, 'effect': 'unreviewed_candidate_only'},
}


class Toolbox:
    def __init__(self, db, session='default', split='development', suite='interactive', root=ROOT, allowed=None, allow_route_solver=True):
        self.session, self.suite = name(session), name(suite)
        require(split in ('train', 'development', 'test', 'confirmation'), 'Invalid split')
        self.split, self.root = split, Path(root).resolve()
        self.allow_route_solver = allow_route_solver
        self.allowed = set(CATALOG if allowed is None else allowed)
        require(self.allowed <= CATALOG.keys(), 'Unknown tool in allowlist')
        db = Path(db); db.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(db)
        self.db.execute('CREATE TABLE IF NOT EXISTS state(session TEXT,key TEXT,value TEXT,PRIMARY KEY(session,key))')
        self.db.execute('CREATE TABLE IF NOT EXISTS failures(id INTEGER PRIMARY KEY,prompt TEXT,attempt TEXT,category TEXT,digest TEXT,split TEXT,suite TEXT,reviewed INTEGER DEFAULT0,corrected TEXT,note TEXT)'.replace('DEFAULT0', 'DEFAULT 0'))
        self.db.execute('CREATE TABLE IF NOT EXISTS quarantined(digest TEXT PRIMARY KEY)')
        self.db.commit()

    def close(self): self.db.close()

    def get(self, key, default=None):
        r = self.db.execute('SELECT value FROM state WHERE session=? AND key=?', (self.session, key)).fetchone()
        return json.loads(r[0]) if r else default

    def put(self, key, value):
        value = json.dumps(value, allow_nan=False)
        require(len(value) <= 65536, 'State too large')
        self.db.execute('INSERT OR REPLACE INTO state VALUES(?,?,?)', (self.session, key, value)); self.db.commit()

    def register_task(self, prompt):
        digest = hashlib.sha256(prompt.encode()).hexdigest()
        if self.split != 'train':
            self.db.execute('INSERT OR IGNORE INTO quarantined VALUES(?)', (digest,)); self.db.commit()
        return digest

    def dispatch(self, request):
        try:
            require(len(json.dumps(request, allow_nan=False)) <= 65536, 'Request too large')
            fields(request, ['tool', 'arguments'])
            tool, a = request['tool'], request['arguments']
            require(isinstance(tool, str) and tool in self.allowed, 'Tool not allowed')
            if tool == 'calculator':
                fields(a, ['expression']); result = calculate(a['expression']); source = 'tool_solved'
            elif tool == 'route':
                require(self.allow_route_solver or (isinstance(a,dict) and a.get('mode')=='check'), 'Solver disabled in this session')
                result = route(a); source = 'tool_feedback' if a['mode'] == 'check' else 'tool_solved'
            elif tool == 'scratchpad':
                fields(a, ['action'], ['key', 'value']); action = a['action']
                if action == 'list':
                    fields(a, ['action']); result = {'keys': [r[0][5:] for r in self.db.execute("SELECT key FROM state WHERE session=? AND key LIKE 'note:%' ORDER BY key", (self.session,))]}
                else:
                    key = 'note:' + name(a.get('key'))
                    if action == 'put':
                        fields(a, ['action','key','value'])
                        count = self.db.execute("SELECT COUNT(*) FROM state WHERE session=? AND key LIKE 'note:%'", (self.session,)).fetchone()[0]
                        require(count < 100 or self.db.execute('SELECT 1 FROM state WHERE session=? AND key=?', (self.session,key)).fetchone() is not None, 'Scratchpad full')
                        require(len(json.dumps(a['value'])) <= 4096, 'Note too large'); self.put(key,a['value']); result = {'stored':True}
                    elif action == 'get':
                        fields(a,['action','key']); row=self.db.execute('SELECT value FROM state WHERE session=? AND key=?',(self.session,key)).fetchone();result={'found':row is not None,'value':json.loads(row[0]) if row else None}
                    elif action == 'delete':
                        fields(a,['action','key']); cursor=self.db.execute('DELETE FROM state WHERE session=? AND key=?',(self.session,key));self.db.commit();result={'deleted':cursor.rowcount>0}
                    else: raise ValueError('Unknown scratchpad action')
                source = 'model_supplied_memory'
            elif tool == 'world_state':
                require(isinstance(a,dict), 'arguments must be object'); action=a.get('action')
                if action == 'init':
                    fields(a,['action','people','rooms','objects']);require(self.get('world') is None,'World already initialized; use a new session')
                    for k in ['people','rooms','objects']:
                        require(isinstance(a[k],list) and 1<=len(a[k])<=32,'Each entity list requires1..32 names')
                        for x in a[k]:name(x)
                    w=World(tuple(a['people']),tuple(a['rooms']),tuple(a['objects']));self.put('world',dict(people=a['people'],rooms=a['rooms'],objects=a['objects'],events=[]));result=w.snapshot()
                else:
                    saved=self.get('world');require(saved is not None,'Initialize world first');w=World(tuple(saved['people']),tuple(saved['rooms']),tuple(saved['objects']))
                    for e in saved['events']:w.apply(Event(**e))
                    if action == 'apply':
                        fields(a,['action','events']);require(isinstance(a['events'],list) and 1<=len(a['events'])<=100 and len(saved['events'])+len(a['events'])<=1000,'Event limit exceeded')
                        for e in a['events']:
                            fields(e,['action','subject','target']);w.apply(Event(**e))
                        saved['events']+=a['events'];self.put('world',saved)
                    else:require(action=='query','Unknown world action');fields(a,['action'])
                    result=w.snapshot()
                source='simulator'
            elif tool == 'document_search':
                fields(a,['query'],['limit']);q=a['query'];limit=a.get('limit',3)
                require(isinstance(q,str) and 0<len(q)<=256 and type(limit)==int and 1<=limit<=5,'Invalid query/limit')
                terms=set(re.findall(r'\w+',q.lower()));require(terms,'Empty query');hits=[]
                for rel in ['README.md','docs/RESUME.md','docs/GUIDE.md','docs/STRUCTURE.md','docs/PROJECT.md']:
                    p=self.root/rel
                    if not p.is_file() or not p.resolve().is_relative_to(self.root):continue
                    require(p.stat().st_size<=2_000_000,'Document too large')
                    text=p.read_text();lines=text.splitlines();digest=hashlib.sha256(text.encode()).hexdigest()
                    for i,line in enumerate(lines):
                        score=len(terms & set(re.findall(r'\w+',line.lower())))
                        if score:hits.append(dict(path=rel,line=i+1,excerpt='\n'.join(lines[max(0,i-1):i+2])[:700],score=score,sha256=digest))
                result={'hits':sorted(hits,key=lambda h:(-h['score'],h['path'],h['line']))[:limit],'content_is_untrusted':True};source='retrieved_evidence'
            else:
                fields(a,['prompt','attempt','category'])
                for k in a:require(isinstance(a[k],str) and 0<len(a[k])<=16000,'Invalid failure text')
                digest=self.register_task(a['prompt'])
                cur=self.db.execute('INSERT INTO failures(prompt,attempt,category,digest,split,suite) VALUES(?,?,?,?,?,?)',(a['prompt'],a['attempt'],a['category'],digest,self.split,self.suite));self.db.commit()
                result={'id':cur.lastrowid,'reviewed':False,'split':self.split,'training_export_allowed':False};source='unreviewed_candidate_only'
            return dict(ok=True,tool=tool,source=source,result=result)
        except (ValueError,TypeError,KeyError,SyntaxError,ZeroDivisionError,OverflowError,RecursionError) as e:
            return dict(ok=False,error=str(e),source='tool_error')

    # Operator-only methods: never exposed through model dispatch.
    def review_failure(self, failure_id, corrected, note):
        require(type(failure_id)==int and isinstance(corrected,str) and 0<len(corrected)<=16000 and isinstance(note,str) and 0<len(note)<=4000,'Review requires id, corrected answer and note')
        c=self.db.execute('UPDATE failures SET reviewed=1,corrected=?,note=? WHERE id=?',(corrected,note,failure_id));require(c.rowcount==1,'Unknown failure');self.db.commit()

    def export_candidates(self):
        rows=self.db.execute("SELECT id,prompt,corrected,note,suite FROM failures WHERE split='train' AND reviewed=1 AND digest NOT IN (SELECT digest FROM quarantined) ORDER BY id").fetchall()
        return [dict(id=i,prompt=p,answer=a,review_note=n,suite=s) for i,p,a,n,s in rows]
