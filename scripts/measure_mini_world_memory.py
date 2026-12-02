"""Bounded MPS memory diagnostic; preserves completed runs and never reads test data."""
import argparse
from datetime import datetime, timezone
import gc
import json
from pathlib import Path
import shutil
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import atomic_json, file_digest


def memory_hook(sample):
    def hook(model, args, output):
        sample("forward", True, list(args[0].shape))
        # A forward hook must return None to leave model output unchanged.
    return hook


def worker():
    import torch
    import train
    from scripts.train_mini_world import preflight
    from mini_world_data import batch, shuffled_batches, generate_answers
    from scripts.evaluate_mini_world import read_predictions
    config = json.loads((ROOT / 'mini-world-config.json').read_text())
    metadata = json.loads((ROOT / 'diagnostic.json').read_text())
    for name, expected in metadata['inputs_sha256'].items():
        if file_digest(ROOT / name) != expected:
            raise ValueError(f'Input changed: {name}')
    train.SOFTCAP = 15.0
    train.LABEL_SMOOTHING = 0.0
    torch.set_num_threads(4)
    torch.manual_seed(config['seed'])
    start = time.monotonic()
    points, forwards = [], []
    stage = 'startup'
    phase_cleanups = []
    use_cleanup = metadata.get('phase_cleanup', False)
    if use_cleanup:
        from mini_world_memory import clear_phase_cache

    def sample(label, forward=False, shape=None):
        torch.mps.synchronize()
        row = {'label': label, 'stage': stage, 'seconds': time.monotonic()-start,
               'tensor_bytes': torch.mps.current_allocated_memory(),
               'driver_bytes': torch.mps.driver_allocated_memory()}
        if shape is not None:
            row['shape'] = shape
        if forward:
            forwards.append(row)
        else:
            points.append(row)
            atomic_json(ROOT/'memory-points.json', points)
            print(json.dumps(row), flush=True)
        if time.monotonic()-start > 240:
            raise TimeoutError('Diagnostic exceeded 240 seconds')
        return row

    def clear(label):
        gc.collect()
        torch.mps.synchronize()
        torch.mps.empty_cache()
        sample(label)

    sample('startup')
    tokenizer, rows, examples, preflight_report = preflight(config)
    model = train.GPT(train.GPTConfig(**config['model'])).to('mps')
    model.init_weights(); model.float()
    sample('fresh_model')
    hook = model.register_forward_hook(memory_hook(sample))
    stage = 'initial_untrained_evaluation'
    generate_answers(model, examples['dev'], tokenizer, 'mps', config['max_new_tokens'])
    sample('after_initial_evaluation')
    if use_cleanup:
        phase_cleanups.append(clear_phase_cache('after_initial_evaluation'))
        sample('after_initial_evaluation_cleanup')
    # Legacy mode preserves caches until after the training probe.
    stage = 'training_probe'
    optimizer = torch.optim.AdamW(model.parameters(), lr=config['learning_rate'], weight_decay=0.0)
    iterator = shuffled_batches(examples['train'], config['batch_size'], config['seed'])
    for step in range(200):
        model.train()
        x, y = batch(next(iterator), tokenizer.get_bos_token_id(), 'mps')
        optimizer.zero_grad(set_to_none=True)
        loss = model(x,y)
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite diagnostic loss')
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        optimizer.step()
        sample('update', True)
        if (step+1) % 50 == 0:
            sample(f'after_training_{step+1}')
    clear('after_training_empty_cache_live_optimizer')
    optimizer.zero_grad(set_to_none=True)
    del optimizer, x, y, loss, iterator
    gc.collect()
    sample('optimizer_released')
    if use_cleanup:
        phase_cleanups.append(clear_phase_cache('after_training_release'))
        sample('optimizer_released_empty_cache')
    else:
        clear('optimizer_released_empty_cache')
    stage = 'checkpoint_load'
    saved = torch.load(ROOT/'model_checkpoint.pt', map_location='cpu', weights_only=True)
    model.load_state_dict(saved['model_state_dict'], strict=True)
    del saved
    sample('trained_checkpoint_loaded')
    stage = 'trained_evaluation_first'
    first = generate_answers(model, examples['dev'], tokenizer, 'mps', config['max_new_tokens'])
    sample('after_trained_evaluation_first')
    stage = 'trained_evaluation_repeat_without_clear'
    second = generate_answers(model, examples['dev'], tokenizer, 'mps', config['max_new_tokens'])
    sample('after_trained_evaluation_repeat')
    if use_cleanup:
        phase_cleanups.append(clear_phase_cache('after_evaluation'))
        sample('after_evaluation_empty_cache')
    else:
        clear('after_evaluation_empty_cache')
    stage = 'trained_evaluation_repeat_after_clear'
    third = generate_answers(model, examples['dev'], tokenizer, 'mps', config['max_new_tokens'])
    sample('after_trained_evaluation_post_clear')
    expected = read_predictions(ROOT/'reference_predictions.jsonl')
    if first != expected or second != expected or third != expected:
        raise ValueError('Diagnostic changed checkpoint predictions')
    stage = 'second_model_reload'
    restored = train.GPT(train.GPTConfig(**config['model'])).to('mps')
    restored.init_weights(); restored.float()
    saved = torch.load(ROOT/'model_checkpoint.pt', map_location='cpu', weights_only=True)
    restored.load_state_dict(saved['model_state_dict'], strict=True)
    generate_answers(restored, examples['dev'][:16], tokenizer, 'mps', config['max_new_tokens'])
    sample('second_model_reload_and_generation')
    stage = 'cleanup'
    hook.remove()
    del model, restored, saved
    gc.collect()
    sample('all_models_deleted')
    clear('all_models_deleted_empty_cache')
    result = {'phase_cleanups': phase_cleanups, 'phase_cleanup': use_cleanup, 'points': points, 'forward_samples': forwards, 'training_probe_steps': 200,
              'predictions_match_original_all_400_three_passes': True,
              'final_test_read': False, 'elapsed_seconds': time.monotonic()-start,
              'torch': str(torch.__version__), 'python': sys.version,
              'limitations': ['200 training updates, not a full 2000-update reproduction',
                             'Sampled synchronized allocations, not continuous peaks or physical resident memory',
                             'Forward hooks add synchronization and may affect timing',
                             'No checkpoint changes saved; temporary training only probes memory']}
    atomic_json(ROOT/'result.json', result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-run', type=Path)
    parser.add_argument('--phase-cleanup', action='store_true', help='Verify current phase cleanup helper against saved predictions')
    parser.add_argument('--worker', action='store_true')
    args = parser.parse_args()
    if args.worker:
        worker(); return
    if not args.source_run:
        parser.error('--source-run is required')
    source = args.source_run.resolve()
    metadata = json.loads((source/'run.json').read_text())
    if metadata['status'] != 'completed':
        raise ValueError('Requires a completed source run')
    inputs = dict(metadata['files_sha256'])
    inputs['model_checkpoint.pt'] = metadata['checkpoint_sha256']
    inputs['predictions.jsonl'] = file_digest(source/'predictions.jsonl')
    for name, expected in inputs.items():
        if file_digest(source/name) != expected:
            raise ValueError(f'Source checksum mismatch: {name}')
    name = 'mini-world-memory-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:6]
    run = ROOT/'runs'/name
    run.mkdir()
    for filename in inputs:
        destination = run/('reference_predictions.jsonl' if filename == 'predictions.jsonl' else filename)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source/filename, destination)
    for filename in ['scripts/measure_mini_world_memory.py', 'scripts/run_reconstructed.py']:
        shutil.copy2(ROOT/filename, run/filename)
    if args.phase_cleanup:
        shutil.copy2(ROOT/'mini_world_memory.py', run/'mini_world_memory.py')
    hashes = {str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()}
    record = {'status':'running','phase_cleanup':args.phase_cleanup,'source_run':str(source),'inputs_sha256':hashes,
              'protocol':'initial dev evaluation; 200 training updates; clear cache; load saved checkpoint; three dev evaluation passes; second model reload; cleanup',
              'worker_seconds':240,'supervisor_seconds':300,'final_test_read':False}
    atomic_json(run/'diagnostic.json', record)
    print('Diagnostic:', run, flush=True)
    from scripts.run_reconstructed import supervise
    code, stopped, timed_out = supervise([sys.executable,'-u',str(run/'scripts/measure_mini_world_memory.py'),'--worker'],
                                         run,run/'diagnostic.log',300)
    record.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code == 0 else 'failed',exit_code=code)
    if code == 0:
        record['result_sha256'] = file_digest(run/'result.json')
    atomic_json(run/'diagnostic.json',record)
    raise SystemExit(code)


if __name__ == '__main__':
    main()
