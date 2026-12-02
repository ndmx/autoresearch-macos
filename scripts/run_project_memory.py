"""One frozen paired memory integration pilot; no retries or training."""
import json
import shutil
import time
from datetime import datetime, timezone
from model_tools import ROOT
from project_memory import Claim, Notebook
from memory_agent import run_memory
from project_memory_data import DATA, PROTOCOL
from run_support import atomic_json, file_digest


def score(case, result):
    answer = result.get('answer')
    clarification = 'expected_clarification' in case
    if clarification:
        correct = (result['status'] == 'clarification' and not result['trace']
                   and result['clarify']['field'] == case['expected_clarification'])
        answer_correct = correct
        citations_correct = None
        eligible = set()
    else:
        expected = case['expected']
        answer_correct = bool(answer and all(answer[k] == expected[k]
                              for k in ('status', 'value', 'alternatives')))
        citations_correct = bool(answer and answer['citations'] == expected['citations'])
        correct = answer_correct and citations_correct
        eligible = {expected['value']} if expected['status'] == 'known' else set(expected['alternatives'])
    asserted = set()
    if answer:
        if answer['value'] is not None:
            asserted.add(answer['value'])
        asserted.update(answer['alternatives'])
    trace = result['trace']
    return dict(correct=bool(correct), answer_correct=bool(answer_correct),
                citations_correct=citations_correct,
                unsupported_values=sorted(asserted - eligible),
                query_exact=(bool(trace) and trace[0]['action'].get('arguments') == case['query'])
                if 'query' in case else None)


def summarize(outputs):
    result = {}
    for arm in ('raw', 'memory'):
        rows = [r for r in outputs if r['arm'] == arm]
        result[arm] = dict(total=len(rows), correct=sum(r['score']['correct'] for r in rows),
                          answer_correct=sum(r['score']['answer_correct'] for r in rows),
                          citations_correct=sum(r['score']['citations_correct'] is True for r in rows),
                          unsupported_cases=sum(bool(r['score']['unsupported_values']) for r in rows),
                          exact_queries=sum(r['score']['query_exact'] is True for r in rows),
                          categories={c: dict(correct=sum(r['score']['correct'] for r in rows if r['category'] == c),
                                              total=sum(r['category'] == c for r in rows))
                                      for c in sorted({r['category'] for r in rows})})
    by = {(r['id'], r['arm']): r['score']['correct'] for r in outputs}
    ids = {r['id'] for r in outputs}
    pairs = [(by[(i, 'raw')], by[(i, 'memory')]) for i in ids
             if (i, 'raw') in by and (i, 'memory') in by]
    result['fixes'] = sum(not a and b for a, b in pairs)
    result['regressions'] = sum(a and not b for a, b in pairs)
    m = result['memory']
    result['gates'] = dict(complete=len(pairs) == 24,
                          primary=m['correct'] >= 22,
                          gain=result['fixes'] - result['regressions'] >= 2,
                          no_regressions=result['regressions'] == 0,
                          conflicts=m['categories'].get('conflict', {}).get('correct') == 4,
                          clarification=m['categories'].get('clarification', {}).get('correct') == 4,
                          unsupported=m['unsupported_cases'] == 0)
    return result


def main():
    manifest = json.loads((DATA / 'manifest.json').read_text())
    assert file_digest(PROTOCOL) == manifest['protocol_sha256']
    for name, digest in manifest['files'].items():
        assert file_digest(DATA / name) == digest
    run = ROOT / 'runs' / ('project-memory-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    run.mkdir()
    sources = ['project_memory.py', 'run_support.py', 'lessons/mini_world.py',
               'docs/PROJECT_MEMORY_INTEGRATION_PROTOCOL.md',
               'docs/PROJECT_MEMORY_RESOURCE_AMENDMENT.md'] + ['scripts/' + n + '.py' for n in
               ('memory_agent', 'use_project_memory', 'project_memory_data', 'run_project_memory',
                'tool_learning_runtime', 'tracker_runtime', 'model_tools', 'tracker_service',
                'native_final', 'direct_events')]
    for rel in sources:
        target = run / 'source' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, target)
    shutil.copytree(DATA, run / 'data')
    meta = dict(status='running', run=run.name, sources={n: file_digest(ROOT / n) for n in sources},
                outputs=[], started_at=datetime.now(timezone.utc).isoformat(),
                runtime=dict(seed=42, temperature=0.6, top_p=0.95, top_k=20, max_tokens=4096, max_swap_growth_mib=2560))
    start, engine = time.monotonic(), None

    def save():
        meta['seconds'] = time.monotonic() - start
        if engine:
            meta['memory'] = engine.memory
        meta['summary'] = summarize(meta['outputs'])
        atomic_json(run / 'run.json', meta)

    save()
    try:
        from tool_learning_runtime import ToolExtractor
        from tracker_runtime import model_info
        engine = ToolExtractor('baseline', max_swap_growth_mib=2560)
        meta['model'] = dict(engine.identity)
        notebooks = json.loads((run / 'data/notebooks.json').read_text())
        cases = json.loads((run / 'data/cases.json').read_text())
        for index, case in enumerate(cases):
            book = Notebook(Claim(**row) for row in notebooks[case['notebook']])
            for arm in (('raw', 'memory') if index % 2 == 0 else ('memory', 'raw')):
                engine.reset(42)
                started = time.monotonic()
                result = run_memory(case['question'], book, engine, arm)
                row = dict(id=case['id'], category=case['category'], arm=arm,
                           result=result, score=score(case, result),
                           generations=engine.generations, tokens=engine.tokens,
                           seconds=time.monotonic() - started)
                meta['outputs'].append(row)
                save()
                print(case['id'], arm, result['status'], row['score'], flush=True)
        assert model_info()[2] == meta['model'], 'Model files changed during evaluation'
        for name, digest in meta['sources'].items():
            assert file_digest(ROOT / name) == digest, 'Source changed during evaluation'
        meta['model_files_unchanged'] = True
        meta['status'] = 'completed'
        save()
        print('COMPLETE', run, json.dumps(meta['summary']), flush=True)
    except BaseException as exc:
        meta.update(status='failed', error=repr(exc))
        save()
        raise


if __name__ == '__main__':
    main()
