"""Audit a frozen integration snapshot without model inference or snapshot writes."""
import argparse
import json
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('run', type=Path)
    a = p.parse_args()
    run = a.run.resolve()
    # Replay using the exact snapshotted implementation, not later edits.
    sys.path.insert(0, str(run / 'source'))
    sys.path.insert(0, str(run / 'source/scripts'))
    from run_support import file_digest
    from memory_agent import Notebook, MemoryTool, initial_messages, run_memory
    from project_memory import Claim
    from run_project_memory import score, summarize
    from native_final import extract_final
    from tracker_service import GenerationError
    meta = json.loads((run / 'run.json').read_text())
    for name, digest in meta['sources'].items():
        assert file_digest(run / 'source' / name) == digest, name
    manifest = json.loads((run / 'data/manifest.json').read_text())
    for name, digest in manifest['files'].items():
        assert file_digest(run / 'data' / name) == digest, name
    assert file_digest(run / 'source/docs/PROJECT_MEMORY_INTEGRATION_PROTOCOL.md') == manifest['protocol_sha256']
    cases = json.loads((run / 'data/cases.json').read_text())
    lookup = {c['id']: c for c in cases}
    notebooks = json.loads((run / 'data/notebooks.json').read_text())
    seen, generations, calls = set(), 0, 0
    for row in meta['outputs']:
        pair = (row['id'], row['arm'])
        assert pair not in seen
        seen.add(pair)
        case = lookup[row['id']]
        book = Notebook(Claim(**r) for r in notebooks[case['notebook']])
        assert len(row['generations']) == 1
        generation = row['generations'][0]
        assert generation['messages'] == initial_messages(case['question'], MemoryTool(book), row['arm'])
        error = None
        if generation['finish_reason'] == 'length':
            error = 'Response token limit'
        else:
            try:
                final = extract_final(generation['text'], True)
            except ValueError as exc:
                error = str(exc)
        def replay_generate(_):
            if error is not None:
                raise GenerationError(error)
            return final
        replay = run_memory(case['question'], book, replay_generate, row['arm'])
        assert replay == row['result'], pair
        assert score(case, replay) == row['score'], pair
        assert row['tokens'] == generation['tokens']
        generations += 1
        calls += len(replay['trace'])
    assert summarize(meta['outputs']) == meta['summary']
    # Verify on-disk base/adapter identity separately; no model load or GPU work.
    import tracker_runtime
    tracker_runtime.ROOT = Path(__file__).resolve().parents[1]
    identity = tracker_runtime.model_info()[2]
    assert identity == meta['model']
    inherited = 0
    if 'parent' in meta:
        parent = meta['parent']
        assert file_digest(run / 'parent-run.json') == parent['sha256']
        original = Path(__file__).resolve().parents[1] / 'runs' / parent['run'] / 'run.json'
        assert file_digest(original) == parent['sha256']
        saved = json.loads((run / 'parent-run.json').read_text())
        inherited = parent['inherited_outputs']
        assert meta['outputs'][:inherited] == saved['outputs']
    result = dict(run=run.name, run_sha256=file_digest(run / 'run.json'),
                  source_files=len(meta['sources']), data_files=len(manifest['files']),
                  recorded_outputs=len(seen), generations_replayed=generations,
                  tool_calls_replayed=calls, planned_generations=48,
                  missing_completed_outputs=48-len(seen),
                  status=meta['status'], model_files_match=True,
                  inherited_outputs=inherited, new_outputs=len(seen)-inherited,
                  parent_unchanged=True if 'parent' in meta else None,
                  inference_coverage_complete=len(seen)==48,
                  audit='passed_for_all_48_recorded_outcomes' if len(seen)==48 else 'passed_for_recorded_outputs_only',
                  limitation=('All outcomes verified; runner failed its final bookkeeping assertion. Snapshot remains unchanged.' if meta['status'] != 'completed' else 'Authored pilot only; not a broad generalization benchmark.') if len(seen)==48 else 'Partial run; no overall performance claim.')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
