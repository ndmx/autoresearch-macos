# Balanced entity/context training

Predeclared September25,2026 before model scoring. Hypothesis: more complete,
balanced training entity/context combinations reduce the frozen diagnostic's
sensitivities without changing architecture/loss/update budget.

Two FRESH 2,523,591-parameter models, seeds42/43; same initialization path, AdamW
.001, weight decay0, batch16, clip1, FP32, 2,000 updates or180 training seconds,
sequential runs. Disposable20-update smoke; no adaptive extensions. Supervisor
training cap plus600 seconds. Same frozen tracker. No old checkpoint continuation.

Retain all5,712 training occurrence IDs and their action/template assignments,
so batch ordering and action/template exposure match each structured baseline.
Within each action/template, cycle a fixed shuffled exhaustive entity grid with
sorted two-person schemas, both objects, both active people and all applicable
rooms. Each variant's count differs by at most1 within that stratum. All1,584
unique training-template prompts covered. Includes irrelevant schema object
swaps for movement. Training inputs are local events, not coherent augmented
whole stories; original672 stories remain a diagnostic, not the new training set.
Only data entity/context assignments change. No held-out templates in training.

Baselines: structured-extraction-20260925T144330Z-9c663d and
structured-extraction-20260925T144513Z-824b5b. Reproduce saved480 development outputs
before scoring additional prompts. Compare the same480 story diagnostics and
5,280 local swap-grid cases. Primary improvement requires >=5 percentage points
in unseen-group (syntax/lexical/both_new) story accuracy, BOTH seeds, with no answer
regression in any of those groups OR old_wording/old_both. Reliability separately
requires >=95% story answers and >=90% pairs in every newer group, both seeds.
Report action/argument/exact events and swap flips; do not count trained grid as
unseen data. Report balanced training-event accuracy and original-story accuracy
separately. Same32,000 occurrences/96,000 categorical labels if full budget finishes.

Additional predeclared confirmation:240 paired stories re-rendered with six new
syntax templates in balanced_extraction.FRESH (two/action), render seed20261006.
Underlying trajectories were previously inspected; WORDING is new and absent from
training. No arbitrary-language/final-test claim. Same new rows for baseline/new
models; report answers/pairs, require no confirmation regression in either seed
for acceptance. This set is not used to choose epochs/hyperparameters. Preserve
raw predictions, baseline comparisons, source/data/checkpoints and phase memory.
Smoke omits confirmation scoring; full runs remain fixed regardless of scores.
Full old+fresh development outputs must reproduce after new checkpoint reload;
verify checkpoints, exact batch action/template schedule and frozen tracker replay.
Final test, parent weights and20M experiment unchanged. No commits or publication.

User prediction pending; no answer assumed.

## Completed results — reject as a replacement

No user prediction was received before scoring. Both fixed fresh runs completed
2,000 updates, 32,000 event occurrences / 96,000 categorical labels; training
71.88/73.39 seconds, seeds42/43. Balanced training events5,712/5,712 correct and
original672 story answers/pairs all correct for both. This is actual supervised
weight training, but the resulting generalization is worse on the primary groups.

Story answers, prior structured baseline → balanced:

| Group | Seed42 | Seed43 |
|---|---:|---:|
| Familiar forms | 100% → 100% | 100% → 100% |
| Syntax (48) | 68.8% → 0% | 83.3% → 25.0% |
| Lexical (48) | 100% → 100% | 100% → 100% |
| Both new (48) | 75.0% → 0% | 83.3% → 29.2% |
| Long familiar forms | 100% → 100% | 100% → 100% |
| Unfamiliar pooled (144) | 81.3% → 33.3% | 88.9% → 51.4% |
| Fresh syntax confirmation (240) | 72.5% → 68.3% | 0.8% → 0% |

Primary improvement, reliability and confirmation non-regression gates FAIL.
Keep earlier structured models as baselines; no snapshot is overwritten/deleted.
The new confirmation also exposes how fragile the previous baseline already was
(seed43 only2/240 before this experiment). These authored development checks do
not establish broad language understanding for any checkpoint.

There are benefits: both models now get all240 older diagnostic stories right,
including old_wording/old_both, and all528 old-wording grid events. Prior old wording
story scores were11/48 and9/48 for seed42;36/48 and34/48 for seed43. But those gains
do not offset the primary regressions under the fixed protocol.

Correctness-flipping grid blocks, baseline → balanced:

| Intervention | Seed42 | Seed43 |
|---|---:|---:|
| Active person | 80 → 14 | 36 → 31 |
| Object | 12 → 18 | 0 → 3 |
| Room | 54 → 0 | 24 → 0 |
| Schema order | 0 → 0 | 0 → 3 |

Fewer flips can mean consistently WRONG. Seed42 gets0/144 entity variants of
“The room that {s} goes to is the {t}.” and its travels counterpart; seed43 gets
0/48 variants of “The person taking the {t} is {s}.” and its lifting counterpart.
Thus entity balancing is insufficient to learn the intended syntactic mapping.
This does not prove augmentation is useless in general or isolate the internal
shortcut; it rejects this fixed data intervention as a reliable replacement.

Runs:
- Smoke: `balanced-extraction-20260925T150013Z-97265f`.
- Seed42: `balanced-extraction-20260925T150127Z-cf052e`.
- Seed43: `balanced-extraction-20260925T150327Z-c56b12`.

125 tests pass. Source/data/parent/output hashes, regenerated balanced inputs and
confirmation, full batch/action/template schedule, Adam steps, balanced-event fit,
grid scores and complete old/fresh frozen-tracker replay verified. Initial control
outputs match parents; workers regenerate all720 development outputs/histories
identically after reload. Maximum sampled MPS driver260,161,536 bytes (~0.260GB),
end live tensors0; not a continuous peak. No extra runs or adaptive changes. Original
final test and20M track unchanged. No active jobs. Everything local/uncommitted.
[Verified record](records/balanced-extraction-result.json).

The user subsequently chose to pause training and consolidate evidence. [Research decision](RESEARCH_DECISION.md) supersedes the suggested automatic next syntax experiment. Current next task: a justified written experiment case and evaluation specification, with no training.
