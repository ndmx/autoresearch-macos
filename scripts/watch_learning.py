"""Generate a reproducible, read-only comparison from saved local models."""
import argparse
import gc
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import atomic_json, file_digest

PROMPTS = [
    {'id': 'story', 'label': 'Story', 'text': 'Once upon a time, a little cat', 'reference': ' sat on a mat.'},
    {'id': 'python', 'label': 'Python', 'text': 'def add(a, b):\n    return', 'reference': ' a + b\n'},
    {'id': 'math', 'label': 'Arithmetic', 'text': 'Question: What is 2 + 3?\nAnswer:', 'reference': ' 5.'},
    {'id': 'explanation', 'label': 'Explanation', 'text': 'To add two numbers, first', 'reference': ' write down both numbers.'},
]
STAGES = [
    ('untrained', 'Before training', 'experiment-20260923T235002Z-3c63ae', True),
    ('short', '10-second run', 'experiment-20260923T234148Z-9d796b', False),
    ('baseline', '5-minute run', 'experiment-20260923T235002Z-3c63ae', False),
]


def generate(model, prompt_ids, device, count=64, seed=2026, temperature=0.8):
    """Sample autoregressively; keep the initial, untempered distribution separate."""
    import torch
    if not prompt_ids or count < 1 or not math.isfinite(temperature) or temperature <= 0:
        raise ValueError('Need a prompt, positive token count, and positive finite temperature')
    if len(prompt_ids) + count > model.config.sequence_len:
        raise ValueError('Prompt plus continuation exceeds model context')
    rng = torch.Generator(device='cpu').manual_seed(seed)
    ids = list(prompt_ids)
    first_probs = None
    with torch.inference_mode():
        for _ in range(count):
            x = torch.tensor([ids], dtype=torch.long, device=device)
            logits = model(x)[0, -1].float().cpu()
            if not torch.isfinite(logits).all():
                raise ValueError('Nonfinite model logits')
            if first_probs is None:
                first_probs = torch.softmax(logits, dim=-1)
            probs = torch.softmax(logits / temperature, dim=-1)
            token = int(torch.multinomial(probs, 1, generator=rng).item())
            ids.append(token)
    return ids[len(prompt_ids):], first_probs


def worker(run_dir, untrained, output):
    import torch
    run_dir = run_dir.resolve()
    metadata = json.loads((run_dir / 'run.json').read_text())
    config = json.loads((run_dir / 'experiment.json').read_text())
    assert metadata['status'] == 'completed'
    for name, expected in metadata['source_sha256'].items():
        assert file_digest(run_dir / name) == expected, name
    checkpoint = run_dir / 'model_checkpoint.pt'
    assert file_digest(checkpoint) == metadata['checkpoint_sha256']
    tokenizer_dir = Path(config['corpus']) / 'cache/tokenizer'
    for name, expected in metadata['tokenizer_sha256'].items():
        assert file_digest(tokenizer_dir / name) == expected, name
    sys.path.insert(0, str(run_dir))
    ns = runpy.run_path(str(run_dir / 'train.py'), run_name='watch_model')
    from prepare import Tokenizer
    tokenizer = Tokenizer.from_directory(str(tokenizer_dir))
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    torch.manual_seed(config['seed'])
    torch.set_float32_matmul_precision('high')
    saved = torch.load(checkpoint, map_location='cpu', weights_only=True)
    with torch.device('meta'):
        model = ns['GPT'](ns['GPTConfig'](**saved['config']))
    model.to_empty(device=device)
    model.init_weights()  # match training initialization and mixed parameter dtypes
    if not untrained:
        model.load_state_dict(saved['model_state_dict'], strict=True)
    model.eval()
    records = []
    for i, prompt in enumerate(PROMPTS):
        ids = tokenizer.encode(prompt['text'], prepend=tokenizer.get_bos_token_id())
        generated, first = generate(model, ids, device, seed=2026+i)
        values, indices = first.topk(5)
        reference = tokenizer.encode(prompt['reference'])
        # Teacher forcing: each reference token is scored with the correct preceding tokens.
        full = torch.tensor([ids + reference], dtype=torch.long, device=device)
        with torch.inference_mode():
            logits = model(full)[0, len(ids)-1:len(ids)+len(reference)-1].float()
            target = torch.tensor(reference, dtype=torch.long, device=device)
            nll = torch.nn.functional.cross_entropy(logits, target).item()
        records.append({**prompt, 'prompt_token_ids': ids, 'generated_token_ids': generated,
            'continuation': tokenizer.decode(generated),
            'prefixes': [tokenizer.decode(generated[:j]) for j in range(65)],
            'first_token_choices': [{'id': int(index), 'text': tokenizer.decode([int(index)]), 'probability': float(value)} for value,index in zip(values,indices)],
            'first_token_entropy_bits': float(-(first * first.clamp_min(1e-30).log2()).sum()),
            'reference_nll_nats_per_token': nll, 'reference_token_ids': reference})
        print(('untrained' if untrained else run_dir.name), prompt['id'], flush=True)
    state = {name: tensor.detach().cpu() for name,tensor in model.state_dict().items()}
    # Fingerprint reconstructed initialization or loaded state without changing source snapshots.
    import hashlib
    state_hash = hashlib.sha256()
    for name,tensor in sorted(state.items()):
        state_hash.update(name.encode());state_hash.update(tensor.contiguous().reshape(-1).view(torch.uint8).numpy().tobytes())
    atomic_json(output, {'run': run_dir.name, 'untrained': untrained, 'training_seed': config['seed'],
        'training_seconds': 0 if untrained else config['training_seconds'],
        'steps': 0 if untrained else metadata['metrics']['num_steps'],
        'model_config': saved['config'], 'state_sha256': state_hash.hexdigest(),
        'checkpoint_sha256': None if untrained else metadata['checkpoint_sha256'],
        'source_sha256': metadata['source_sha256'], 'tokenizer_sha256': metadata['tokenizer_sha256'],
        'corpus_manifest_sha256': metadata['corpus_manifest_sha256'], 'train_settings': config['train'],
        'inference_device': device, 'prompts': records})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', type=Path)
    parser.add_argument('--untrained', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT/'docs/records/watch-learning.json')
    args = parser.parse_args()
    if args.worker:
        worker(args.worker,args.untrained,args.output)
        return
    stages = []
    with tempfile.TemporaryDirectory() as tmp:
        for sid,label,run,untrained in STAGES:
            path = Path(tmp)/(sid+'.json')
            command = [sys.executable, str(Path(__file__).resolve()), '--worker', str(ROOT/'runs'/run), '--output', str(path)]
            if untrained: command.append('--untrained')
            subprocess.run(command, check=True)
            stages.append({'id':sid,'label':label,**json.loads(path.read_text())})
    for stage in stages[1:]:
        for key in ['model_config','train_settings','tokenizer_sha256','corpus_manifest_sha256','training_seed']:
            assert stage[key] == stages[0][key], key
    result = {'schema_version':1, 'comparison':'Separate fresh runs with different time-based schedules; not a continuous training trajectory.',
        'generation':{'tokens':64,'temperature':0.8,'top_k':None,'top_p':None,'sampling_seeds':[2026,2027,2028,2029],
            'special_tokens':'No suppression or stop rule; reserved tokens remain visible.','probability_display':'Raw next-token probabilities at temperature 1, before sampling.'},
        'limitations':['Handwritten demonstration prompts, not a benchmark or guaranteed unseen examples.',
            'Untrained model reconstructed with saved architecture and seed on MPS; no original step-zero checkpoint exists.',
            'Sample text is not curated or corrected. Prefix playback is recorded inference, not live training.',
            'Different budgets change the learning-rate schedule, so outputs do not isolate training duration alone.'],
        'stages':stages}
    atomic_json(args.output,result)
    print('Saved',args.output,flush=True)

if __name__ == '__main__':
    main()
