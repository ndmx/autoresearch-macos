"""Fetch a bounded, revision-pinned training-only SmolTalk pilot; no model training."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import file_digest

REPO = 'HuggingFaceTB/smol-smoltalk'


def main():
    import requests
    from datasets import load_dataset
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'data/assistant-pilot-v1')
    parser.add_argument('--revision', help='Pinned source commit; default resolves current main once')
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    revision = args.revision
    if revision is None:
        response = requests.get(f'https://huggingface.co/api/datasets/{REPO}', timeout=30)
        response.raise_for_status(); revision = response.json()['sha']
    if len(revision) != 40 or any(c not in '0123456789abcdef' for c in revision):
        raise ValueError('Use a full source commit hash')
    response = requests.get(f'https://huggingface.co/datasets/{REPO}/resolve/{revision}/README.md', timeout=30)
    response.raise_for_status(); card = response.text
    dataset = load_dataset(REPO, split='train', streaming=True, revision=revision)
    examples = []; seen = set(); rejected = Counter(); scanned = 0
    for row in dataset:
        scanned += 1
        messages = row.get('messages')
        if not isinstance(messages, list) or len(messages) < 2 or any(
                not isinstance(m, dict) or m.get('role') not in ('system','user','assistant')
                or not isinstance(m.get('content'), str) or not m['content'].strip() for m in messages):
            rejected['schema'] += 1
        elif messages[-1]['role'] != 'assistant' or not any(m['role']=='user' for m in messages):
            rejected['no_completed_answer'] += 1
        elif sum(len(m['content']) for m in messages) > 12000:
            rejected['over_12000_characters'] += 1
        else:
            messages = [{'role':m['role'], 'content':m['content']} for m in messages]
            prompt = json.dumps(messages[:-1], sort_keys=True, ensure_ascii=False)
            group = hashlib.sha256(prompt.encode()).hexdigest()
            if group in seen:
                rejected['duplicate_prompt'] += 1
            else:
                seen.add(group)
                examples.append({'id':group,'source':row.get('source','unspecified'),
                                 'split':'validation' if int(group[:8],16)%10==0 else 'train',
                                 'messages':messages})
        if len(examples) == 512 or scanned == 2000:
            break
    if len(examples) < 100 or not any(r['split']=='validation' for r in examples):
        raise ValueError('Insufficient usable examples')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'SOURCE_README.md').write_text(card)
    for split in ('train','validation'):
        (args.output/(split+'.messages.jsonl')).write_text(''.join(
            json.dumps({'messages':e['messages']},ensure_ascii=False)+'\n' for e in examples if e['split']==split))
    (args.output/'audit.jsonl').write_text(''.join(json.dumps(e,ensure_ascii=False)+'\n' for e in examples))
    manifest = {'name':'assistant-pilot-v1','repository':REPO,'revision':revision,
                'source_split':'train','source_card_license':'apache-2.0' if 'license: apache-2.0' in card else 'inspect SOURCE_README.md',
                'scanned':scanned,'accepted':len(examples),'rejected':dict(rejected),
                'split_counts':dict(Counter(e['split'] for e in examples)),
                'source_counts':dict(Counter(e['source'] for e in examples)),
                'split_policy':'sha256 of all prompt messages, mod10=0 validation; exact prompt deduplication',
                'files_sha256':{p.name:file_digest(p) for p in args.output.iterdir() if p.is_file()},
                'builder_sha256':file_digest(Path(__file__)), 'training_launched':False,
                'limitations':['First usable 512 rows within first 2000 scanned; not a representative random sample',
                               'Schema, length and exact prompt checks only; answers not independently fact-checked',
                               'Near-duplicate and semantic overlap not audited',
                               'Character cap is not a tokenizer/context-length guarantee',
                               'Pilot validates a future SFT pipeline; not evidence of a useful assistant',
                               'Use a compatible chat trainer and pretrained model; not the specialist runner']}
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))


if __name__ == '__main__':
    main()
