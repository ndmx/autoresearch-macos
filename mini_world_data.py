"""Answer-only causal language-model examples, independent of training execution."""
import random
import torch

INSTRUCTION = 'Track the objects. Answer with only kitchen, garden, hall, or unknown.\n'


def prompt_text(row):
    # Deliberately exclude answer, event trace, category, and all IDs.
    return INSTRUCTION + row['story'] + '\nQuestion: ' + row['question'] + '\nAnswer:'


def encode_example(row, tokenizer, context, max_new_tokens):
    prompt = tokenizer.encode(prompt_text(row), prepend=tokenizer.get_bos_token_id())
    eos = tokenizer.enc.encode_single_token('<|reserved_1|>')
    answer = tokenizer.encode(' ' + row['answer']) + [eos]
    if len(answer) > max_new_tokens or len(prompt) + max_new_tokens > context:
        raise ValueError('Example exceeds answer allowance or context; no truncation allowed')
    full = prompt + answer
    # x[i] predicts full[i+1]. First answer is predicted by final prompt token.
    targets = [-1] * (len(prompt) - 1) + answer
    return {'id': row['id'], 'prompt': prompt, 'x': full[:-1], 'y': targets}


def batch(examples, pad_id, device):
    if not examples:
        raise ValueError('Empty batch')
    length = max(len(e['x']) for e in examples)
    x = torch.full((len(examples), length), pad_id, dtype=torch.long)
    y = torch.full_like(x, -1)
    for i, example in enumerate(examples):
        x[i, :len(example['x'])] = torch.tensor(example['x'])
        y[i, :len(example['y'])] = torch.tensor(example['y'])
    # Right padding follows real tokens: causal attention cannot see it.
    return x.to(device), y.to(device)


def shuffled_batches(examples, batch_size, seed):
    if not examples or batch_size < 1:
        raise ValueError('Nonempty examples and positive batch size required')
    rng = random.Random(seed)
    while True:
        order = list(range(len(examples)))
        rng.shuffle(order)
        for i in range(0, len(order), batch_size):
            yield [examples[j] for j in order[i:i + batch_size]]


@torch.inference_mode()
def generate_answers(model, examples, tokenizer, device, max_new_tokens, batch_size=16):
    model.eval()
    eos = tokenizer.enc.encode_single_token('<|reserved_1|>')
    pad = tokenizer.get_bos_token_id()
    answers = {}
    for start in range(0, len(examples), batch_size):
        group = examples[start:start + batch_size]
        sequences = [list(e['prompt']) for e in group]
        if any(len(seq) + max_new_tokens > model.config.sequence_len for seq in sequences):
            raise ValueError('Generation exceeds context')
        generated = [[] for _ in group]
        done = [False] * len(group)
        for _ in range(max_new_tokens):
            lengths = [len(seq) for seq in sequences]
            x = torch.full((len(group), max(lengths)), pad, dtype=torch.long, device=device)
            for i, seq in enumerate(sequences):
                x[i, :len(seq)] = torch.tensor(seq, device=device)
            logits = model(x)[torch.arange(len(group), device=device),
                              torch.tensor(lengths, device=device) - 1]
            if not torch.isfinite(logits).all():
                raise ValueError('Nonfinite generation logits')
            tokens = logits.argmax(-1).tolist()
            for i, token in enumerate(tokens):
                if done[i]:
                    continue
                if token == eos:
                    done[i] = True
                else:
                    generated[i].append(token)
                    sequences[i].append(token)
            if all(done):
                break
        for e, tokens in zip(group, generated):
            answers[e['id']] = tokenizer.decode(tokens).strip()
    return answers
