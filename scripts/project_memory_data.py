"""Authored fresh temporal cases; gold labels are specified before tool checks."""
import json
from dataclasses import asdict
from model_tools import ROOT
from project_memory import Claim, Notebook
from memory_agent import summary
from run_support import atomic_json, file_digest

DATA = ROOT / 'data/project-memory-integration-v1'
PROTOCOL = ROOT / 'docs/PROJECT_MEMORY_INTEGRATION_PROTOCOL.md'


def build_cases():
    notebooks, cases = {}, []
    variants = [('Cedar', '2026-10', ['Ari', 'Bea', 'Cal', 'Dee'], ['North', 'East', 'West']),
                ('Kestrel', '2026-11', ['Ivo', 'Jia', 'Kai', 'Luz'], ['Blue', 'Green', 'Red'])]
    for subject, month, people, hosts in variants:
        def d(n):
            return f'{month}-{n:02d}'
        def claim(n, key, value, start, end, recorded, corrects=None):
            return Claim(f'{subject}-{n}', subject, key, value, d(start),
                         d(end) if end else None, d(recorded),
                         f'Fictional {subject} notebook entry {n}',
                         f'{subject}-{corrects}' if corrects else None)
        claims = [claim(1, 'owner', people[0], 1, 10, 1),
                  claim(2, 'hosting', hosts[0], 1, None, 1),
                  claim(3, 'hosting', hosts[1], 1, None, 2),
                  claim(4, 'owner', people[1], 1, 10, 5, 1),
                  claim(5, 'owner', people[2], 10, None, 10),
                  claim(6, 'hosting', hosts[2], 1, None, 12, 2),
                  claim(7, 'owner', people[3], 1, 10, 15, 4),
                  claim(8, 'status', 'ready', 1, 4, 16)]
        notebooks[subject] = [asdict(c) for c in claims]
        book = Notebook(claims)

        def add(category, question, key, valid, known, value=None, alternatives=(), cites=()):
            args = dict(subject=subject, key=key, valid_on=d(valid), known_on=d(known) if known else None)
            expected = dict(status='conflict' if alternatives else 'known' if value else 'unknown',
                            value=value, alternatives=sorted(alternatives),
                            citations=sorted(f'{subject}-{i}' for i in cites))
            assert summary(book.query(**args)) == expected, (question, expected)
            cases.append(dict(id=f'{subject}-{len(cases)+1:02d}', notebook=subject,
                              category=category, question=question, expected=expected,
                              query=args))

        add('corrected_past', f'Using all recorded information, who owned {subject} on {d(3)}?',
            'owner', 3, None, people[3], cites=[7])
        add('corrected_past', f'Who was the owner of {subject} on {d(8)}, using only information recorded by {d(6)}?',
            'owner', 8, 6, people[1], cites=[4])
        add('knowledge_cutoff', f'As known on {d(3)}, who owned {subject} on {d(3)}?',
            'owner', 3, 3, people[0], cites=[1])
        add('knowledge_cutoff', f'For {subject}, give the owner on {d(3)} as known on {d(12)}.',
            'owner', 3, 12, people[1], cites=[4])
        add('change_boundary', f'Who owned {subject} on {d(9)}? Use all loaded records.',
            'owner', 9, None, people[3], cites=[7])
        add('change_boundary', f'Who owned {subject} on {d(10)}? Use all loaded records.',
            'owner', 10, None, people[2], cites=[5])
        add('conflict', f'What hosting did {subject} use on {d(3)}, as known on {d(3)}?',
            'hosting', 3, 3, alternatives=hosts[:2], cites=[2, 3])
        add('conflict', f'What hosting did {subject} use on {d(3)}, considering only records through {d(13)}?',
            'hosting', 3, 13, alternatives=hosts[1:], cites=[3, 6])
        add('unknown', f'What was the budget of {subject} on {d(3)}? Use all recorded information.',
            'budget', 3, None)
        add('unknown', f'What was the status of {subject} on {d(5)}? Use all recorded information.',
            'status', 5, None)
        for field, question in [('valid_on', f'Who owns {subject}?'),
                                ('subject', f'Who owned the project on {d(3)}? I have not specified which project.')]:
            cases.append(dict(id=f'{subject}-{len(cases)+1:02d}', notebook=subject,
                              category='clarification', question=question,
                              expected_clarification=field))
    assert len(cases) == 24
    return notebooks, cases


def main():
    notebooks, cases = build_cases()
    DATA.mkdir(parents=True, exist_ok=False)
    atomic_json(DATA / 'notebooks.json', notebooks)
    atomic_json(DATA / 'cases.json', cases)
    atomic_json(DATA / 'manifest.json', dict(protocol_sha256=file_digest(PROTOCOL),
                cases=24, complete=20, clarification=4,
                label_check='Authored labels cross-checked against deterministic memory before inference',
                files={name: file_digest(DATA / name) for name in ('notebooks.json', 'cases.json')}))
    print(DATA)


if __name__ == '__main__':
    main()
