"""Score answer-only predictions against a checksum-verified miniature-world split."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def load_split(directory, split):
    manifest = json.loads((directory / 'manifest.json').read_text())
    name = split + '.jsonl'
    payload = (directory / name).read_bytes()
    if hashlib.sha256(payload).hexdigest() != manifest['files'][name]:
        raise ValueError(f'Checksum mismatch: {name}')
    return [json.loads(line) for line in payload.splitlines()]


def score(rows, predictions):
    expected = {row['id'] for row in rows}
    if len(expected) != len(rows) or set(predictions) != expected:
        raise ValueError('Predictions must contain exactly one answer for every example ID')
    if any(not isinstance(answer, str) for answer in predictions.values()):
        raise ValueError('Every prediction must be a string')
    report = {}
    for category in ['overall'] + sorted({r['category'] for r in rows}):
        group = rows if category == 'overall' else [r for r in rows if r['category'] == category]
        correct = sum(predictions[r['id']].strip() == r['answer'] for r in group)
        report[category] = {'count': len(group), 'correct': correct,
                            'accuracy': correct / len(group),
                            'answer_counts': dict(Counter(r['answer'] for r in group))}
    return report


def read_predictions(path):
    predictions = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row['id'] in predictions:
            raise ValueError('Duplicate prediction ID')
        predictions[row['id']] = row['answer']
    return predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--split', choices=('dev', 'test'), default='dev')
    parser.add_argument('--final-test', action='store_true', help='Explicitly unlock final test scoring')
    parser.add_argument('--predictions', type=Path)
    args = parser.parse_args()
    if args.split == 'test' and not args.final_test:
        parser.error('Final test is reserved; use --final-test only after model selection')
    rows = load_split(args.data, args.split)
    counts = Counter(r['answer'] for r in load_split(args.data, 'train'))
    majority = sorted(counts, key=lambda answer: (-counts[answer], answer))[0]
    report = {'split': args.split, 'majority_answer': majority,
              'majority_baseline': score(rows, {r['id']: majority for r in rows})}
    if args.predictions:
        report['model'] = score(rows, read_predictions(args.predictions))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
