"""Loss metadata alongside the unchanged packed token stream."""
import json
from pathlib import Path
import numpy as np
from document_data import load_pools, weighted_records, packed_batches

GROUPS = {'stories': 0, 'arithmetic': 1, 'tracking': 2}
WEIGHTS = (.6, .2, .2)
TOKEN_MASK = (1 << 16) - 1


def encode_record(tokens, group, answer_start=None):
    tokens = np.asarray(tokens, dtype=np.int64)
    if tokens.min() < 0 or tokens.max() > TOKEN_MASK:
        raise ValueError('Token ID outside packed metadata range')
    selected = np.ones(len(tokens), dtype=np.int64)
    if group != 'stories':
        if answer_start is None or not 1 < answer_start < len(tokens):
            raise ValueError('QA answer boundary required')
        selected[:answer_start] = 0
        selected[0] = 1  # BOS ends the previous record; domain fixed after packing.
    return tokens | (GROUPS[group] << 16) | (selected << 18)


def metadata_pools(corpus, tokenizer):
    pools, weights = load_pools(corpus, 'train')
    rows = [json.loads(line) for line in (Path(corpus)/'train.jsonl').open()]
    output = {}
    for group, records in pools.items():
        group_rows = [r for r in rows if r['group'] == group]
        output[group] = []
        for row, tokens in zip(group_rows, records, strict=True):
            ids = tokenizer.encode(row['text'], prepend=tokenizer.get_bos_token_id())
            if ids != tokens.tolist(): raise ValueError('Token cache mismatch')
            boundary = None
            if group != 'stories':
                prompt, answer = row['text'].rsplit('Answer:', 1)
                if answer.strip() != str(row['answer']): raise ValueError('Label mismatch')
                prefix = tokenizer.encode(prompt+'Answer:', prepend=tokenizer.get_bos_token_id())
                if ids[:len(prefix)] != prefix: raise ValueError('BPE boundary crosses answer prefix')
                boundary = len(prefix)
            output[group].append(encode_record(tokens, group, boundary))
    return output, weights


def decode_batch(encoded_x, encoded_y, bos):
    x, y = encoded_x & TOKEN_MASK, encoded_y & TOKEN_MASK
    groups = (encoded_y >> 16) & 3
    previous_groups = (encoded_x >> 16) & 3
    groups = np.where(y == bos, previous_groups, groups)
    selected = ((encoded_y >> 18) & 1).astype(bool)
    return x, y, groups, selected


def objective(token_losses, groups, selected, mode):
    if mode == 'full': return token_losses.mean()
    if mode != 'focus': raise ValueError('Unknown objective')
    terms = []
    for group, weight in enumerate(WEIGHTS):
        mask = (groups == group) & selected
        if not bool(mask.any().item()): raise ValueError('Missing supervised domain in batch')
        terms.append(weight * token_losses[mask].mean())
    return sum(terms)
