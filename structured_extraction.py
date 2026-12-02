"""Learned action classifier and two pointers into visible entity mentions."""
import re
import torch
from torch import nn
from torch.nn import functional as F
from train import GPT, GPTConfig, norm
import curated_tracking as ct

ACTIONS = ('move', 'place', 'pick_up')


def observations(rows, tokenizer):
    """No event/state/answer metadata is read here; schema identifies mentions only."""
    items = []
    for row in rows:
        vocabulary = row['names'] + row['rooms']
        pattern = re.compile(r'\b(?:' + '|'.join(re.escape(v) for v in sorted(vocabulary, key=len, reverse=True)) + r')\b')
        for i, sentence in enumerate(row['story'].splitlines()):
            prompt = ct.event_prompt(row, sentence)
            ids = tokenizer.encode(prompt, prepend=tokenizer.get_bos_token_id())
            # Byte ends preserve exact locations even when a name spans BPE tokens.
            ends = []; offset = 0
            for token in ids[1:]:
                offset += len(tokenizer.enc.decode_single_token_bytes(token)); ends.append(offset)
            prefix = prompt.index('Event: ') + len('Event: ')
            mentions = list(pattern.finditer(sentence))
            if not mentions: raise ValueError('No visible schema entities')
            candidates = [m.group() for m in mentions]
            positions = [next(j+1 for j, end in enumerate(ends)
                              if end >= len(prompt[:prefix+m.end()].encode())) for m in mentions]
            if len(ids) > 512: raise ValueError('Context overflow')
            items.append(dict(id=row['id']+':'+str(i), prompt=ids,
                              candidates=candidates, positions=positions))
    return items


def training_items(rows, tokenizer):
    items = observations(rows, tokenizer)
    labels = {e['id']: e['target'].split() for e in ct.extraction_items(rows)}
    for item in items:
        action, subject, target = labels[item['id']]
        if item['candidates'].count(subject) != 1 or item['candidates'].count(target) != 1:
            raise ValueError('Training requires unique argument mentions')
        item['label'] = [ACTIONS.index(action), item['candidates'].index(subject), item['candidates'].index(target)]
    return items


def batch(items, pad, device):
    length = max(len(i['prompt']) for i in items)
    count = max(len(i['positions']) for i in items)
    x = torch.full((len(items), length), pad, dtype=torch.long, device=device)
    positions = torch.zeros((len(items), count), dtype=torch.long, device=device)
    mask = torch.zeros((len(items), count), dtype=torch.bool, device=device)
    last = torch.tensor([len(i['prompt'])-1 for i in items], device=device)
    for b, item in enumerate(items):
        x[b, :len(item['prompt'])] = torch.tensor(item['prompt'], device=device)
        positions[b, :len(item['positions'])] = torch.tensor(item['positions'], device=device)
        mask[b, :len(item['positions'])] = True
    return x, last, positions, mask


class StructuredExtractor(GPT):
    def __init__(self, config):
        super().__init__(GPTConfig(**config))
        # Preserve original backbone initialization; replace unused vocabulary head.
        self.init_weights(); self.float()
        del self.lm_head
        width = self.config.n_embd
        self.action = nn.Linear(width, len(ACTIONS))
        self.subject_query = nn.Linear(width, width, bias=False)
        self.target_query = nn.Linear(width, width, bias=False)

    def forward(self, idx, last, positions, mask):
        _, length = idx.shape
        x = norm(self.transformer.wte(idx)); x0 = x
        for i, block in enumerate(self.transformer.h):
            x = self.resid_lambdas[i]*x + self.x0_lambdas[i]*x0
            ve = self.value_embeds[str(i)](idx) if str(i) in self.value_embeds else None
            x = block(x, ve, (self.cos[:, :length], self.sin[:, :length]), self.window_sizes[i])
        x = norm(x)
        query = x[torch.arange(len(idx), device=idx.device), last]
        candidates = x.gather(1, positions[..., None].expand(-1, -1, x.shape[-1]))
        pointers = [(candidates * head(query)[:, None]).sum(-1)/(x.shape[-1]**.5)
                    for head in (self.subject_query, self.target_query)]
        # Only absent/padded mentions are masked: no gold roles or action/type constraints.
        return (self.action(query), *(p.masked_fill(~mask, -1e9) for p in pointers))


def loss(logits, labels):
    return sum(F.cross_entropy(output, labels[:, i]) for i, output in enumerate(logits))/3


@torch.no_grad()
def predict(model, items, pad, device='mps'):
    model.eval(); output = {}
    for start in range(0, len(items), 64):
        group = items[start:start+64]
        indices = [p.argmax(-1).cpu().tolist() for p in model(*batch(group, pad, device))]
        for b, item in enumerate(group):
            output[item['id']] = ' '.join((ACTIONS[indices[0][b]], item['candidates'][indices[1][b]], item['candidates'][indices[2][b]]))
    return output


def field_scores(rows, extracted):
    result = {}
    for category in ['overall'] + sorted({r['category'] for r in rows}):
        group = rows if category == 'overall' else [r for r in rows if r['category'] == category]
        gold = ct.extraction_items(group)
        counts = dict(action=0, subject=0, target=0, arguments=0, exact=0)
        for item in gold:
            predicted = extracted[item['id']].split(); expected = item['target'].split()
            matches = [len(predicted)==3 and predicted[i]==expected[i] for i in range(3)]
            for key, match in zip(('action','subject','target'), matches): counts[key] += int(match)
            counts['arguments'] += int(all(matches[1:])); counts['exact'] += int(all(matches))
        result[category] = dict(events=len(gold), **counts)
    return result
