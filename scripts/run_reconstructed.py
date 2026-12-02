"""Run a validated experiment with live metrics and explicit recovery."""
import argparse
import ast
import codecs
from datetime import datetime, timezone
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import selectors
import signal
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import load_config, validate_config, config_digest, file_digest, atomic_json

digest = file_digest

def with_constants(source, values):
    lines=source.splitlines(True)
    found=set()
    edits=[]
    for node in ast.parse(source).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            key=node.targets[0].id
            if key in values:
                edits.append((node.lineno-1,node.end_lineno,f'{key} = {values[key]!r}\n'))
                found.add(key)
    if found!=set(values):raise ValueError(f'Constants not found: {set(values)-found}')
    for start,end,line in reversed(edits):lines[start:end]=[line]
    return ''.join(lines)


def supervise(command, cwd, log_path, timeout, env=None):
    """Stream output, forward stop requests, and always reap the child group."""
    stopped = False
    timed_out = False
    stop_deadline = None
    child = subprocess.Popen(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, start_new_session=True)
    def signal_child(sig):
        try:
            os.killpg(child.pid, sig)
        except ProcessLookupError:
            pass

    def request_stop(signum, frame):
        nonlocal stopped, stop_deadline
        stopped = True
        if stop_deadline is None:
            stop_deadline = time.monotonic() + 30
            if child.poll() is None:
                signal_child(signal.SIGINT)
    previous = {sig: signal.signal(sig, request_stop) for sig in (signal.SIGINT, signal.SIGTERM)}
    decoder = codecs.getincrementaldecoder('utf-8')(errors='replace')
    deadline = time.monotonic() + timeout
    try:
        with selectors.DefaultSelector() as selector, open(log_path, 'ab') as log:
            selector.register(child.stdout, selectors.EVENT_READ)
            while selector.get_map():
                now = time.monotonic()
                if now >= deadline and stop_deadline is None:
                    timed_out = True
                    request_stop(signal.SIGTERM, None)
                if stop_deadline is not None and now >= stop_deadline and child.poll() is None:
                    signal_child(signal.SIGKILL)
                for key, _ in selector.select(0.2):
                    data = os.read(key.fileobj.fileno(), 8192)
                    if not data:
                        selector.unregister(key.fileobj)
                        continue
                    log.write(data)
                    log.flush()
                    print(decoder.decode(data), end='', flush=True)
            print(decoder.decode(b'', final=True), end='', flush=True)
        code = child.wait()
        return code, stopped, timed_out
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
        if child.poll() is None:
            signal_child(signal.SIGKILL)
        child.wait()
        child.stdout.close()


def verify_corpus(corpus):
    manifest = json.loads((corpus / 'manifest.json').read_text())
    for info in manifest['outputs'].values():
        if digest(corpus / info['file']) != info['sha256']:
            raise ValueError('Corpus checksum mismatch')
    for name, expected in manifest.get('assets_sha256', {}).items():
        if digest(corpus / name) != expected:
            raise ValueError(f'Corpus asset checksum mismatch: {name}')
    train = set(json.loads((corpus / 'train.document-hashes.json').read_text()))
    val = set(json.loads((corpus / 'validation.document-hashes.json').read_text()))
    if not train or not val or train & val:
        raise ValueError('Corpus splits must be nonempty and disjoint')
    if manifest.get('format') == 'intact-jsonl-v2':
        groups = {}
        for split in ('train', 'validation'):
            with (corpus / manifest['outputs'][split]['file']).open() as handle:
                records = [json.loads(line) for line in handle if line.strip()]
            expected_ids = train if split == 'train' else val
            if {r['id'] for r in records} != expected_ids or len(records) != len(expected_ids):
                raise ValueError('Record IDs differ from split membership')
            groups[split] = {r['parallel_group'] for r in records if 'parallel_group' in r}
        if groups['train'] & groups['validation']:
            raise ValueError('Parallel Bible passages cross the split')
        for name, expected in manifest['frozen_tokenizer_sha256'].items():
            if digest(corpus / 'cache/tokenizer' / name) != expected:
                raise ValueError('Frozen tokenizer checksum mismatch')
    return manifest


def setup_run(config, resume=None):
    if resume:
        run_dir = resume.resolve()
        metadata = json.loads((run_dir / 'run.json').read_text())
        if metadata.get('runner_schema') not in (2, 3) or metadata.get('status') not in ('interrupted', 'failed', 'timed_out'):
            raise ValueError('Resume requires an interrupted/failed run created by this runner')
        config = load_config(run_dir / 'experiment.json')
        if config_digest(config) != metadata['experiment_sha256']:
            raise ValueError('Saved experiment configuration has changed')
        for name, expected in metadata['source_sha256'].items():
            if digest(run_dir / name) != expected:
                raise ValueError(f'Saved source has changed: {name}')
        if not (run_dir / 'training_checkpoint.pt').is_file():
            raise ValueError('This run has no recovery checkpoint')
        if metadata.get('recovery_checkpoint_sha256') != digest(run_dir / 'training_checkpoint.pt'):
            raise ValueError('Recovery checkpoint checksum mismatch')
        current_packages = {name: importlib.metadata.version(name) for name in metadata['packages']}
        if current_packages != metadata['packages'] or platform.platform() != metadata['platform'] or sys.version != metadata['python']:
            raise ValueError('Resume requires the recorded Python, packages, and platform')
        corpus = Path(config['corpus'])
        verify_corpus(corpus)
        if digest(corpus / 'manifest.json') != metadata['corpus_manifest_sha256']:
            raise ValueError('Corpus manifest changed since this run')
        for name, expected in metadata['tokenizer_sha256'].items():
            if digest(corpus / 'cache/tokenizer' / name) != expected:
                raise ValueError('Tokenizer changed since this run')
        metadata['attempts'].append({'started_at': datetime.now(timezone.utc).isoformat(), 'resume': True})
        metadata['resumed'] = True
        metadata.pop('error', None)
        return run_dir, config, metadata

    validate_config(config)
    corpus = Path(config['corpus'])
    corpus = (ROOT / corpus).resolve() if not corpus.is_absolute() else corpus.resolve()
    config = json.loads(json.dumps(config))
    config['corpus'] = str(corpus)
    manifest = verify_corpus(corpus)
    structured = manifest.get('format') == 'intact-jsonl-v2'
    cache = corpus / 'cache'
    provenance = {'manifest_sha256': digest(corpus / 'manifest.json'), 'prepare_source_sha256': digest(ROOT / 'prepare.py')}
    if structured:
        provenance['document_data_sha256'] = digest(ROOT / 'document_data.py')
    marker = cache / 'tokenizer-provenance.json'
    if cache.exists() and (not marker.exists() or json.loads(marker.read_text()) != provenance):
        raise ValueError('Tokenizer provenance differs or preparation was incomplete; use a new corpus/cache')
    run_dir = ROOT / 'runs' / (datetime.now(timezone.utc).strftime('experiment-%Y%m%dT%H%M%SZ-') + uuid.uuid4().hex[:6])
    run_dir.mkdir(parents=True, exist_ok=False)
    prep = {'CUSTOM_CORPUS': str(corpus / manifest['outputs']['train']['file']), 'CUSTOM_VALIDATION_CORPUS': str(corpus / manifest['outputs']['validation']['file']),
            'CACHE_DIR': str(cache), 'TIME_BUDGET': config['training_seconds'], 'EVAL_TOKENS': config['evaluation_tokens']}
    prepare_source = with_constants((ROOT / 'prepare.py').read_text(), prep)
    source_names = ['prepare.py', 'train.py', 'run_support.py']
    if structured:
        hook = 'from document_data import make_dataloader\n\n'
        sentinel = 'if __name__ == "__main__":'
        if sentinel not in prepare_source:
            raise ValueError('Preparation entry point not found')
        prepare_source = prepare_source.replace(sentinel, hook + sentinel)
        (run_dir / 'document_data.py').write_bytes((ROOT / 'document_data.py').read_bytes())
        source_names.append('document_data.py')
    (run_dir / 'prepare.py').write_text(prepare_source)
    for name in ('train.py', 'run_support.py'):
        (run_dir / name).write_bytes((ROOT / name).read_bytes())
    atomic_json(run_dir / 'experiment.json', config)
    metadata = {
        'runner_schema': 3 if structured else 2, 'name': config['name'], 'status': 'preparing', 'resumed': False,
        'experiment_sha256': config_digest(config), 'seed': config['seed'],
        'corpus_manifest': str(corpus / 'manifest.json'), 'corpus_manifest_sha256': provenance['manifest_sha256'],
        'prepare_overrides': prep, 'train_overrides': config['train'],
        'source_sha256': {name: digest(run_dir / name) for name in source_names},
        'python': sys.version, 'platform': platform.platform(), 'uv_lock_sha256': digest(ROOT / 'uv.lock'),
        'packages': {name: importlib.metadata.version(name) for name in ('torch', 'numpy', 'rustbpe', 'tiktoken', 'pyarrow')},
        'attempts': [{'started_at': datetime.now(timezone.utc).isoformat(), 'resume': False}],
        'tokenizer_provenance': provenance,
    }
    return run_dir, config, metadata


def run(config, resume=None):
    run_dir, config, metadata = setup_run(config, resume)
    corpus = Path(config['corpus'])
    atomic_json(run_dir / 'run.json', metadata)
    print(f'Run folder: {run_dir}', flush=True)
    print(f"Configuration: seed={config['seed']}, budget={config['training_seconds']}s, evaluation={config['evaluation_tokens']} tokens", flush=True)
    try:
        if not resume:
            code, stopped, timed_out = supervise([sys.executable, '-u', 'prepare.py'], run_dir, run_dir / 'prepare.log', 600)
            if code or stopped:
                metadata['status'] = 'timed_out' if timed_out else 'interrupted' if stopped or code in (130, -2) else 'failed'
                return 130 if metadata['status'] == 'interrupted' else 1
            atomic_json(corpus / 'cache/tokenizer-provenance.json', metadata['tokenizer_provenance'])
            metadata['tokenizer_sha256'] = {p.name: digest(p) for p in (corpus / 'cache/tokenizer').iterdir() if p.is_file()}
        metadata['status'] = 'training'
        atomic_json(run_dir / 'run.json', metadata)
        env = os.environ.copy()
        env['AUTORESEARCH_RESUME'] = '1' if resume else '0'
        code, stopped, timed_out = supervise([sys.executable, '-u', 'train.py'], run_dir, run_dir / 'train.log', max(900, config['training_seconds'] * 4), env)
        if code or stopped:
            metadata['status'] = 'timed_out' if timed_out else 'interrupted' if stopped or code in (130, -2) else 'failed'
            metadata['child_exit_code'] = code
            return 130 if metadata['status'] == 'interrupted' else 1
        metrics = json.loads((run_dir / 'metrics.json').read_text())
        if not math.isfinite(metrics['val_bpb']) or metrics['evaluation_tokens'] != config['evaluation_tokens']:
            raise ValueError('Invalid final metrics')
        metadata.update(status='completed', metrics=metrics, checkpoint_sha256=digest(run_dir / 'model_checkpoint.pt'))
        print(f"Completed: validation BPB {metrics['val_bpb']:.6f}; {metrics['num_steps']} steps.", flush=True)
        return 0
    except KeyboardInterrupt:
        metadata['status'] = 'interrupted'
        return 130
    except Exception as exc:
        metadata.update(status='failed', error=str(exc))
        raise
    finally:
        recovery = run_dir / 'training_checkpoint.pt'
        metadata['recovery_checkpoint_sha256'] = digest(recovery) if recovery.is_file() else None
        metadata['attempts'][-1].update(finished_at=datetime.now(timezone.utc).isoformat(), status=metadata['status'])
        atomic_json(run_dir / 'run.json', metadata)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, help='Experiment JSON (default: experiment.json)')
    parser.add_argument('--corpus', type=Path)
    parser.add_argument('--seconds', type=float)
    parser.add_argument('--eval-tokens', type=int)
    parser.add_argument('--seed', type=int)
    parser.add_argument('--resume', type=Path, help='Resume an interrupted run using its saved source/configuration')
    parser.add_argument('--check', action='store_true', help='Validate configuration and print effective settings without starting work')
    args = parser.parse_args()
    if args.resume:
        if any(value is not None for value in (args.config,args.corpus,args.seconds,args.eval_tokens,args.seed)) or args.check:
            parser.error('--resume cannot be combined with configuration overrides')
        return run(None, args.resume)
    config = load_config(args.config or ROOT / 'experiment.json')
    for key, value in [('corpus',str(args.corpus) if args.corpus else None), ('training_seconds',args.seconds), ('evaluation_tokens',args.eval_tokens), ('seed',args.seed)]:
        if value is not None: config[key] = value
    validate_config(config)
    if args.check:
        print(json.dumps(config, indent=2))
        return 0
    return run(config)


if __name__ == '__main__':
    raise SystemExit(main())
