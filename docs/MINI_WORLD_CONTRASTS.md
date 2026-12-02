# Training-data contrast experiment v1

Protocol fixed before training, September 25, 2026.

Hypothesis: matched examples that differ in a carrier movement or drop event will
improve the two-layer specialist's sensitivity to those events. This is a training
recipe experiment; do not change architecture or optimizer in the same run.

## Recipe and fixed conditions

1,200 training stories: retain a seeded sample of 480/960 original familiar stories
and all 240 unknown stories; replace the other 480 with 240 new matched pairs.
Each family (carrier movement, drop/carry) contains 120 pairs, 20 per ordered
start/destination room combination. Paired labels are balanced: 160 per room.
Only the 14 familiar pickup relationships are used; both reserved pairs remain
absent. Each pair differs in one event with equal event count. New stories start
with object placement, then carrier movement/pickup, plus 1–4 unrelated moves
before and after the critical event. All events and answers replay through the
simulator. Maximum training length: 13 events, 157 prompt tokens.

Generator seed 20260926. Exact training-story duplication, development overlaps,
and overlaps with the 1,008 rule-probe stories are rejected. Original v1 development
file is copied byte-for-byte. New paired known-answer stories start with placement,
whereas original known-answer final-test stories start with a move; original
unknown stories do not mention the queried object. Retained training stories
already obey v1 split exclusions. Final-test file is not read or copied; manifest
keeps its original path/hash as a reference.

The same 3,539,012-parameter two-layer model starts from seed 42, with the same
pinned tokenizer, prompt, answer-only loss, AdamW settings, batch size 16, and
greedy decoding. Budget: one run, at most 2,000 updates or 300 training seconds.
Use the existing memory-cleanup runner. If time prevents matching 2,000 updates,
report the mismatch. No search or second seed in this experiment.

## Evaluation fixed before looking at results

Primary: unchanged 400-story development set. Secondary: identical 504 rule pairs,
with overlap checks; verify membership stays unchanged. Final checkpoint only.

Call the intervention promising only if all are met:

- Overall development accuracy at least 65.5% (10 percentage points above 55.5%).
- No development category falls over five percentage points below the baseline:
  familiar >=51%, reserved pair >=47%, long >=9%, unknown >=95%.
- Both-correct carrier-movement pairs >=12%, drop/carry pairs >=46%, and overall
  pair accuracy >=30% (baseline 2.0%, 35.7%, 18.8%).

The stronger original reliability target remains >=80% per tracking category and
>=90% unknown. Passing the exploratory improvement criterion is not passing that
target. Evaluate and record failures without automatic retraining.

## Limits

Training is intentionally tailored to the observed rule failures. The probes are
now diagnostic development evidence, not an independent generalization claim.
Exact exclusion does not remove near-template similarity. The intervention changes
example composition, label frequencies, and a small amount of length variation
as one recipe; it does not identify which ingredient caused an improvement.
Matched example counts/updates do not imply matched token counts or wall time.
Single-seed results are provisional. No claim of general reasoning follows.

## Measured outcome

Run `mini-world-train-20260925T094450Z-518faa` completed 2,000 updates in 119.83
training seconds (baseline: 2,000 updates / 140.51 seconds). Same parameter count,
model, optimizer, seed, batch and limits; 88,794 supervised tokens versus 89,387
previously. The current runner also has the separately verified memory cleanup.
These are historical single-seed comparisons, not replicated controlled estimates.

| Metric | Original recipe | Contrast recipe |
| --- | ---: | ---: |
| Development overall | 55.5% | 56.75% |
| Familiar | 56% | 57% |
| Reserved pickup pair | 52% | 52% |
| Long | 14% | 20% |
| Unknown | 100% | 98% |
| Carrier movement: both correct | 5/252 (2.0%) | 3/252 (1.2%) |
| Drop/carry: both correct | 90/252 (35.7%) | 110/252 (43.7%) |
| All rule pairs: both correct | 95/504 (18.8%) | 113/504 (22.4%) |

The intervention **failed** the predeclared promising criterion and the original
reliability target. It met the no-large-category-regression check but missed the
required overall and rule-pair thresholds. Carrier movement remains especially
weak: model outputs changed between versions in only 8/252 pairs. Some improvements
exist, but more accurate drop handling is not reliable object tracking.

All 59 tests passed. Rebuilding training data was byte-identical; development file
was byte-identical to v1. All 1,008 rule-probe inputs/labels/IDs were unchanged;
no pairs were excluded for training overlap. Snapshot input/source/checkpoint/result
hashes verified, development predictions independently rescored, and strict reload
matched sixteen examples. End-of-run live MPS tensors: zero; driver allocation:
4,158,210,048 bytes (~3.87 GiB). No final-test file was opened by the workflow.

Training and probe snapshots preserved; probe run is
`mini-world-rules-20260925T094715Z-38fcb1`.
[Manifest](records/mini-world-contrasts-manifest.json) and
[full results/acceptance checks](records/mini-world-contrasts-result.json).

Next: measure fit on the new training pairs (clearly labelled training accuracy)
and compare with held-out probe pairs before choosing more updates or four layers.
Do not infer an architecture bottleneck from this failed recipe alone. No further
run is queued, and this candidate is not accepted as a reliable replacement.
