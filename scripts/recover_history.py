"""Recover only explicitly recorded experiment facts from Git messages."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]

def recover():
    log = subprocess.check_output(['git', 'log', '--all', '--reverse', '--format=%H%x1f%cI%x1f%s'], cwd=ROOT, text=True)
    records = []
    for line in log.splitlines():
        sha, date, subject = line.split('\x1f', 2)
        experiment = re.search(r'\bExp\s*(\d+)', subject, re.I)
        score = re.search(r'val_bpb\s*[=:]\s*(\d+(?:\.\d+)?)', subject)
        if not experiment and not score:
            continue
        phase = re.search(r'\bPhase\s*(\d+)', subject, re.I)
        records.append(dict(commit=sha, committed_at=date,
                            experiment=int(experiment[1]) if experiment else None,
                            phase_explicit=int(phase[1]) if phase else None,
                            val_bpb=float(score[1]) if score else None,
                            decision=None, memory_gb=None, training_seconds=None,
                            source='git_commit_subject', description=subject))
    out = ROOT / 'docs/records/experiments.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(records, indent=2) + '\n')
    ids = {r['experiment'] for r in records if r['experiment'] is not None}
    summary = dict(records=len(records), scored_records=sum(r['val_bpb'] is not None for r in records),
                   highest_experiment=max(ids), missing_experiment_ids=sorted(set(range(1,max(ids)+1))-ids),
                   decisions='unknown; commit presence does not establish KEEP',
                   scores='recorded claims, not rerun measurements; different corpora/budgets are not comparable')
    (out.parent/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__ == '__main__':
    recover()
