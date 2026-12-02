"""Resume only incomplete memory-pilot slots into a separate immutable lineage."""
import argparse
import copy
import ast
import json
import shutil
import time
from datetime import datetime, timezone
from model_tools import ROOT
from project_memory import Claim, Notebook
from memory_agent import run_memory
from run_project_memory import score, summarize
from run_support import atomic_json, file_digest


def schedule(cases, outputs):
    all_slots = [(c['id'], arm) for i, c in enumerate(cases)
                 for arm in (('raw', 'memory') if i % 2 == 0 else ('memory', 'raw'))]
    seen = [(r['id'], r['arm']) for r in outputs]
    if len(set(seen)) != len(seen) or seen != all_slots[:len(seen)]:
        raise ValueError('Saved outputs must be a unique original-order prefix')
    return all_slots[len(seen):]


def inherit_outputs(parent):
    return copy.deepcopy(parent['outputs'])


def function_ast(path, name):
    node = next(n for n in ast.parse(path.read_text()).body
                if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.dump(node, include_attributes=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('parent', type=__import__('pathlib').Path)
    args = ap.parse_args()
    parent = args.parent.resolve()
    old = json.loads((parent / 'run.json').read_text())
    assert old['status'] == 'failed' and len(old['outputs']) == 3
    parent_hash = file_digest(parent / 'run.json')
    for name, digest in old['sources'].items():
        assert file_digest(parent / 'source' / name) == digest
        if name not in ('scripts/tracker_runtime.py', 'scripts/tool_learning_runtime.py',
                        'scripts/use_project_memory.py', 'scripts/run_project_memory.py'):
            assert file_digest(ROOT / name) == digest, name
    for name in ('score', 'summarize'):
        assert function_ast(ROOT/'scripts/run_project_memory.py', name) == function_ast(parent/'source/scripts/run_project_memory.py', name)
    for filename in ('tracker_runtime.py', 'tool_learning_runtime.py'):
        before = (parent/'source/scripts'/filename).read_text()
        if filename == 'tracker_runtime.py':
            before = before.replace('    def __init__(self):\n', "    def __init__(self, *, max_swap_growth_mib=128):\n        if type(max_swap_growth_mib) is not int or max_swap_growth_mib <= 0:\n            raise ValueError('Swap growth limit must be a positive integer in MiB')\n        self.max_swap_growth_mib = max_swap_growth_mib\n",1)
            before = before.replace("m['swap_growth_mib']>128", "m['swap_growth_mib']>self.max_swap_growth_mib")
        else:
            before = before.replace("def __init__(self,arm='baseline'):","def __init__(self,arm='baseline', *, max_swap_growth_mib=128):").replace('super().__init__()', 'super().__init__(max_swap_growth_mib=max_swap_growth_mib)',1)
        assert before == (ROOT/'scripts'/filename).read_text(), 'Unexpected runtime change'
    manifest = json.loads((parent/'data/manifest.json').read_text())
    for name, digest in manifest['files'].items():
        assert file_digest(parent/'data'/name) == digest
    assert file_digest(parent/'source/docs/PROJECT_MEMORY_INTEGRATION_PROTOCOL.md') == manifest['protocol_sha256']
    cases = json.loads((parent/'data/cases.json').read_text())
    todo = schedule(cases, old['outputs'])
    assert len(todo) == 45
    run = ROOT/'runs'/('project-memory-continuation-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    run.mkdir()
    sources = list(old['sources']) + ['scripts/continue_project_memory.py',
              'docs/PROJECT_MEMORY_CONTINUATION.md', 'docs/PROJECT_MEMORY_RESOURCE_AMENDMENT.md']
    for name in sources:
        target = run/'source'/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT/name, target)
    shutil.copytree(parent/'data', run/'data')
    shutil.copy2(parent/'run.json', run/'parent-run.json')
    meta = dict(status='running', run=run.name, sources={n:file_digest(ROOT/n) for n in sources},
                parent=dict(run=parent.name, sha256=parent_hash, inherited_outputs=3),
                outputs=inherit_outputs(old), runtime={**old['runtime'], 'max_swap_growth_mib':2560},
                started_at=datetime.now(timezone.utc).isoformat(), pending_slots=todo)
    engine = None
    start = time.monotonic()
    def save():
        meta['seconds'] = time.monotonic()-start
        if engine: meta['memory'] = engine.memory
        meta['summary'] = summarize(meta['outputs'])
        atomic_json(run/'run.json', meta)
    save()
    try:
        from tool_learning_runtime import ToolExtractor
        from tracker_runtime import model_info
        assert model_info()[2] == old['model']
        engine = ToolExtractor('baseline', max_swap_growth_mib=2560)
        assert engine.identity == old['model']
        meta['model'] = dict(engine.identity)
        lookup = {c['id']:c for c in cases}
        notebooks = json.loads((run/'data/notebooks.json').read_text())
        for ident, arm in todo:
            c = lookup[ident]
            book = Notebook(Claim(**r) for r in notebooks[c['notebook']])
            engine.reset(42)
            meta['inflight'] = dict(id=ident, arm=arm)
            save()
            started = time.monotonic()
            result = run_memory(c['question'], book, engine, arm)
            row = dict(id=ident, category=c['category'], arm=arm, result=result,
                       score=score(c,result), generations=engine.generations,
                       tokens=engine.tokens, seconds=time.monotonic()-started)
            meta['outputs'].append(row)
            meta['inflight'] = None
            meta['pending_slots'] = schedule(cases,meta['outputs'])
            save()
            print(ident,arm,result['status'],row['score'],flush=True)
        assert model_info()[2] == old['model']
        assert file_digest(parent/'run.json') == parent_hash
        assert meta['outputs'][:3] == old['outputs']
        for name,digest in meta['sources'].items(): assert file_digest(ROOT/name) == digest
        meta.update(status='completed',model_files_unchanged=True,parent_unchanged=True)
        save()
        print('COMPLETE',run,json.dumps(meta['summary']),flush=True)
    except BaseException as exc:
        meta.update(status='failed',error=repr(exc))
        if engine:
            meta['interrupted_generations'] = engine.generations
            meta['interrupted_tokens'] = engine.tokens
        save()
        raise


if __name__ == '__main__':
    main()
