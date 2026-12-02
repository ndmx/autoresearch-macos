"""Snapshot and run one bounded miniature-world experiment; never reads final test."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import platform
import shutil
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import atomic_json, atomic_checkpoint, file_digest
from scripts.evaluate_mini_world import load_split, score
from mini_world_data import encode_example, batch, shuffled_batches, generate_answers
from mini_world_memory import clear_phase_cache


def load_config(path):
    config = json.loads(path.read_text())
    if config['schema'] != 1:
        raise ValueError('Unknown config schema')
    for key in ('batch_size', 'max_new_tokens', 'max_steps', 'smoke_steps', 'smoke_examples_per_answer'):
        if type(config[key]) is not int or config[key] <= 0:
            raise ValueError(f'Invalid {key}')
    for key in ('learning_rate', 'training_seconds', 'smoke_seconds'):
        if not isinstance(config[key], (int, float)) or not math.isfinite(config[key]) or config[key] <= 0:
            raise ValueError(f'Invalid {key}')
    for value in [config['smoke_accuracy'], config['smoke_loss_ratio'], *config['success'].values()]:
        if not 0 < value <= 1:
            raise ValueError('Threshold must be in (0, 1]')
    return config


def preflight(config):
    from prepare import Tokenizer
    data = ROOT / config['data']
    directory = ROOT / config['tokenizer']
    if file_digest(directory / 'tokenizer.pkl') != config['tokenizer_sha256']:
        raise ValueError('Tokenizer checksum mismatch')
    tokenizer = Tokenizer.from_directory(str(directory))
    if tokenizer.get_vocab_size() != config['model']['vocab_size']:
        raise ValueError('Tokenizer/model vocabulary mismatch')
    rows = {split: load_split(data, split) for split in ('train', 'dev')}
    if {r['story_id'] for r in rows['train']} & {r['story_id'] for r in rows['dev']}:
        raise ValueError('Story split leakage')
    examples = {split: [encode_example(row, tokenizer, config['model']['sequence_len'],
                                      config['max_new_tokens']) for row in group]
                for split, group in rows.items()}
    report = {split: {'examples': len(group), 'max_prompt_tokens': max(len(e['prompt']) for e in group),
                       'max_training_tokens': max(len(e['x']) for e in group),
                       'supervised_tokens': sum(sum(t != -1 for t in e['y']) for e in group)}
              for split, group in examples.items()}
    return tokenizer, rows, examples, report


def worker(config, smoke):
    import torch
    import train
    tokenizer, rows, examples, report = preflight(config)
    atomic_json(ROOT / 'preflight.json', report)
    torch.manual_seed(config['seed'])
    torch.set_num_threads(4)
    train.SOFTCAP = 15.0
    train.LABEL_SMOOTHING = 0.0
    device = 'mps'
    model = train.GPT(train.GPTConfig(**config['model'])).to(device)
    model.init_weights()
    model.float()  # Small specialist uses float32 parameters, including embeddings.
    train_examples = examples['train']
    eval_rows, eval_examples = rows['dev'], examples['dev']
    if smoke:
        chosen = []
        for answer in sorted({r['answer'] for r in rows['train']}):
            chosen += [i for i, r in enumerate(rows['train']) if r['answer'] == answer][:config['smoke_examples_per_answer']]
        train_examples = [examples['train'][i] for i in chosen]
        eval_examples = train_examples
        eval_rows = [rows['train'][i] for i in chosen]
    atomic_json(ROOT / 'training_ids.json', [e['id'] for e in train_examples])
    initial_predictions = generate_answers(model, eval_examples, tokenizer, device, config['max_new_tokens'])
    initial_score = score(eval_rows, initial_predictions)
    memory_phases = [clear_phase_cache('after_initial_evaluation')]
    optimizer = torch.optim.AdamW(model.parameters(), lr=config['learning_rate'], weight_decay=0.0)
    iterator = shuffled_batches(train_examples, config['batch_size'], config['seed'])
    probe_x, probe_y = batch(train_examples[:config['batch_size']], tokenizer.get_bos_token_id(), device)
    with torch.no_grad():
        initial_loss = float(model(probe_x, probe_y).item())
    seconds = config['smoke_seconds'] if smoke else config['training_seconds']
    max_steps = config['smoke_steps'] if smoke else config['max_steps']
    torch.mps.synchronize()
    start = time.monotonic()
    losses = []
    supervised = 0
    x = y = loss = norm = None  # Also safe if the time limit allows no update.
    for step in range(max_steps):
        if time.monotonic() - start >= seconds:
            break
        model.train()
        x, y = batch(next(iterator), tokenizer.get_bos_token_id(), device)
        optimizer.zero_grad(set_to_none=True)
        loss = model(x, y)
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite loss')
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        optimizer.step()
        torch.mps.synchronize()
        supervised += int((y != -1).sum().item())
        losses.append(float(loss.item()))
        if len(losses) % 25 == 0:
            print(json.dumps({'step': len(losses), 'loss': losses[-1],
                              'seconds': round(time.monotonic() - start, 2)}), flush=True)
    elapsed = time.monotonic() - start
    model.eval()
    with torch.no_grad():
        final_loss = float(model(probe_x, probe_y).item())
    optimizer.zero_grad(set_to_none=True)
    del optimizer, iterator, x, y, loss, norm, probe_x, probe_y
    memory_phases.append(clear_phase_cache('after_training_release'))
    predictions = generate_answers(model, eval_examples, tokenizer, device, config['max_new_tokens'])
    final_score = score(eval_rows, predictions)
    checkpoint = ROOT / 'model_checkpoint.pt'
    atomic_checkpoint(checkpoint, {'model_config': config['model'],
                                  'model_state_dict': {k: v.detach().cpu() for k, v in model.state_dict().items()},
                                  'seed': config['seed'], 'steps': len(losses)})
    parameter_count = sum(p.numel() for p in model.parameters())
    del model
    memory_phases.append(clear_phase_cache('after_evaluation_and_model_release'))
    # Strict reload after releasing the original GPU model.
    saved = torch.load(checkpoint, map_location='cpu', weights_only=True)
    restored = train.GPT(train.GPTConfig(**saved['model_config'])).to(device)
    restored.init_weights(); restored.float()
    restored.load_state_dict(saved['model_state_dict'], strict=True)
    reloaded = generate_answers(restored, eval_examples[:16], tokenizer, device, config['max_new_tokens'])
    if any(predictions[key] != answer for key, answer in reloaded.items()):
        raise ValueError('Checkpoint reload changed predictions')
    del restored, saved
    memory_phases.append(clear_phase_cache('after_reload_release'))
    majority_counts = Counter(r['answer'] for r in rows['train'])
    majority = sorted(majority_counts, key=lambda a: (-majority_counts[a], a))[0]
    passed = (final_score['overall']['accuracy'] >= config['smoke_accuracy']
              and final_loss <= initial_loss * config['smoke_loss_ratio']) if smoke else all(
                  final_score[category]['accuracy'] >= threshold for category, threshold in config['success'].items())
    result = {'mode': 'tiny_training_memorization_check' if smoke else 'development_evaluation',
              'parameters': parameter_count, 'steps': len(losses),
              'training_seconds': elapsed, 'supervised_tokens': supervised,
              'initial_probe_loss': initial_loss, 'final_probe_loss': final_loss,
              'losses': losses, 'initial_score': initial_score, 'final_score': final_score,
              'majority_answer': majority,
              'majority_baseline': score(eval_rows, {r['id']: majority for r in eval_rows}),
              'criterion_met': passed, 'checkpoint_sha256': file_digest(checkpoint),
              'reload_predictions_match': True, 'reload_examples': len(reloaded),
              'memory_phases': memory_phases,
              'memory': {'mps_allocated_bytes': torch.mps.current_allocated_memory(),
                         'mps_driver_bytes': torch.mps.driver_allocated_memory()},
              'runtime': {'python': sys.version, 'torch': str(torch.__version__), 'platform': platform.platform()},
              'preflight': report}
    for name, values in [('predictions', predictions), ('initial_predictions', initial_predictions)]:
        (ROOT / (name + '.jsonl')).write_text(''.join(json.dumps({'id': key, 'answer': value}) + '\n'
                                                    for key, value in values.items()))
    atomic_json(ROOT / 'result.json', result)
    print(json.dumps({k: result[k] for k in ('steps', 'training_seconds', 'criterion_met', 'final_score')}), flush=True)


def launch(config, smoke):
    from scripts.run_reconstructed import supervise
    name = ('mini-world-smoke-' if smoke else 'mini-world-train-') + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:6]
    run = ROOT / 'runs' / name
    run.mkdir(parents=True)
    files = ['train.py', 'prepare.py', 'run_support.py', 'experiment.json', 'mini_world_data.py', 'mini_world_memory.py',
             'scripts/train_mini_world.py', 'scripts/evaluate_mini_world.py', 'pyproject.toml', 'uv.lock']
    for filename in files:
        destination = run / filename
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / filename, destination)
    data = run / 'data'; data.mkdir()
    for filename in ('manifest.json', 'train.jsonl', 'dev.jsonl'):
        shutil.copy2(ROOT / config['data'] / filename, data / filename)
    token_dir = run / 'tokenizer'; token_dir.mkdir()
    shutil.copy2(ROOT / config['tokenizer'] / 'tokenizer.pkl', token_dir / 'tokenizer.pkl')
    resolved = dict(config, data='data', tokenizer='tokenizer')
    atomic_json(run / 'mini-world-config.json', resolved)
    hashes = {str(p.relative_to(run)): file_digest(p) for p in run.rglob('*') if p.is_file()}
    metadata = {'status': 'running', 'smoke': smoke, 'files_sha256': hashes,
                'original_config': config, 'final_test_read': False}
    atomic_json(run / 'run.json', metadata)
    print('Run:', run, flush=True)
    command = [sys.executable, '-u', str(run / 'scripts/train_mini_world.py'), '--worker',
               '--config', str(run / 'mini-world-config.json')]
    if smoke:
        command.append('--smoke')
    timeout = (config['smoke_seconds'] if smoke else config['training_seconds']) + 180
    code, stopped, timed_out = supervise(command, run, run / 'run.log', timeout)
    metadata.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code == 0 else 'failed', exit_code=code)
    if code == 0:
        metadata['result_sha256'] = file_digest(run / 'result.json')
        metadata['checkpoint_sha256'] = file_digest(run / 'model_checkpoint.pt')
    atomic_json(run / 'run.json', metadata)
    if code:
        raise SystemExit(code)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT / 'experiments/mini-world-v1.json')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    config = load_config(args.config)
    if args.worker:
        worker(config, args.smoke)
    elif args.check:
        print(json.dumps(preflight(config)[3], indent=2))
    else:
        preflight(config)
        launch(config, args.smoke)


if __name__ == '__main__':
    main()
