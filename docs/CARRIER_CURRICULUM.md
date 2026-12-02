# Carrier curriculum, stage 1

Protocol fixed before training, September 25, 2026.

Goal: learn that an object follows its carrier's movement, and stays put when a
different person moves. Isolate this from dropping, multiple objects, distractor
padding, and long sequences. This is a new, simpler task distribution; its score
must not be compared as an overall improvement on the prior mixed mini-world dev.

## Stories and splits

Every story has five events:

1. Carrier moves to initial room.
2. Queried object is placed in that room.
3. Other person moves to that room.
4. Carrier picks up the object.
5. Carrier OR other person moves to a different room.

A pair differs only in the subject of event 5, producing different correct answers.
The other person's setup event prevents identical positive stories from leaking
across role-combination splits. Evaluation of setup-order generalization swaps
steps 1 and 2, preserving valid actions and labels. There are no drop events,
extra objects, or appended distractors. The other person's movement is a necessary
negative control. Names and room tokens are familiar; no unseen vocabulary tested.

Keep both historical reserved pickup pairs absent everywhere. Enumerate the four
people, four objects, and six distinct ordered room pairs. Hold out these directed
carrier/other roles: Maya/Leo, Leo/Nora, Nora/Sam, Sam/Maya. Other directed roles are
training roles; reversing the same names is a different assignment.

| Group | Stories | Pairs | Setup order |
| --- | ---: | ---: | --- |
| Training | 336 | 168 | Move then place; eight available directed role assignments |
| Unseen roles | 168 | 84 | Move then place |
| Unseen order | 336 | 168 | Place then move; training roles |
| Both unseen | 168 | 84 | Place then move; reserved roles |

Every room label is equally frequent within each group. All events/labels replay
through the simulator. Every story/ID is unique across the entire curriculum;
whole matched pairs remain together. Original six/seven-event rule probes and
original final-test data are not used for building or training this curriculum.
No final-test file is read or created. This curriculum's eval groups are development
checks, not a replacement for the frozen final test.

## Training and gate

Fresh two-layer GPT with the existing tokenizer, width, optimizer, loss, seed 42,
and batch size 16. Same 2,000-update / 300-training-second cap. No pretrained
checkpoint, tools, lookup state, or internal simulator state is fed to the model.
The complete five-event story and question are the input; answer plus stop token
is the target. Max prompt length is 82 tokens; no truncation.

Gate fixed before results:

- Seen training pairs: both correct on >=95% (at least 160/168).
- Each unseen group: individual accuracy >=95% AND both-correct pair accuracy >=90%.
- All original integrity/reload checks must pass.

If the gate fails, do not add dropping or distractions. Retain the run and inspect
errors. If it passes, record success only for this bounded curriculum and design
the next stage separately. No automatic multi-run search. One seed gives no
reproducibility estimate; entity/template permutations are correlated. First-room
or last-room heuristics can score 50% individually but 0% on full pairs.

## Verification commands

```sh
uv run --frozen python scripts/build_carrier_curriculum.py --output data/carrier-curriculum-v1-reproduction
uv run --frozen python scripts/train_mini_world.py --config experiments/carrier-curriculum-v1.json --check
```

Training requires deliberately omitting `--check`. The existing rule-probe script's
`--training-fit` mode measures seen pairs afterward. Use `summarize` on the saved
development predictions to compute paired correctness per holdout category.

## First outcome

Run `mini-world-train-20260925T100251Z-a545b1`: 2,000 updates in 74.53 training
seconds. Model remained the two-layer 3,539,012-parameter GPT. No tools at inference.

| Group | Individual answers correct | Both answers in pair correct |
| --- | ---: | ---: |
| Seen training | 334/336 (99.4%) | 166/168 (98.8%) |
| Unseen roles | 148/168 (88.1%) | 64/84 (76.2%) |
| Unseen setup order | 322/336 (95.8%) | 154/168 (91.7%) |
| Both unseen | 152/168 (90.5%) | 68/84 (81.0%) |
| All unseen | 622/672 (92.6%) | 286/336 (85.1%) |

The training gate passed; the unseen-role and joint gates FAILED. Stage 1 is not
complete and no dropping/distractor stage was added. Accuracy is encouraging on
this simpler distribution, not evidence of an improvement from 54–57% on the old
mixed-story task. Fixed templates still leave possible positional shortcuts.

Role-only individual scores: Maya carrier / Leo other 36/36; Leo/Nora 36/36;
Nora/Sam 36/48; Sam/Maya 40/48. Do not add failing evaluation examples to training
or weaken the thresholds. This is one seed and correlated template permutations.

All 61 tests passed, including label replay, one-event differences, balanced labels,
role/order exclusions, and duplicate rejection. Both splits reproduced byte for
byte. Source/input/checkpoint/result hashes verified, dev predictions independently
rescored, strict checkpoint reload matched 16 answers, and all original final-test
data remained unopened. Training-fit snapshot:
`mini-world-fit-20260925T100435Z-79e1de`. Zero live GPU tensors at completion;
driver allocation 365,264,896 bytes (~348 MiB), an end reading, not a peak.

[Dataset manifest](records/carrier-curriculum-manifest.json) and
[results, pair scores, role breakdown and all 50 dev errors](records/carrier-curriculum-result.json).

Next proposed comparison: keep this exact curriculum, holdouts, two-layer model,
seed and optimizer fixed; test a longer update budget as a separate bounded
experiment. Current checkpoint lacks optimizer state, so a controlled longer run
must start fresh under the existing runner, not pretend to resume AdamW state.
Predeclare its cap and reuse this gate. No further run is queued. If generalization
still fails, inspect/replicate the role asymmetry before increasing complexity.

## Longer-training protocol (declared before runs)

September 25, 2026: user authorized longer training runs. Run exactly two fresh
seed-42 comparisons, 5,000 updates / 300 training seconds and 10,000 updates /
600 training seconds, sequentially. Supervisor adds 180 seconds plus 30-second
stop grace per run. Keep the data, tokenizer, two-layer architecture, batch size,
optimizer, learning rate, greedy evaluation, and all acceptance gates unchanged.
No optimizer-state resume is available. Only the update budget and its safety
time cap change. Save every outcome, including regressions; no adaptive sweep.

Hypothesis: extra updates improve training fit and may improve unseen roles;
memorization alone may instead leave or worsen the generalization gap. Compare
both-correct pair accuracy and individual accuracy per group at all three budgets.
Measure training fit for both new checkpoints, verify hashes and checkpoint reload,
and retain the original frozen final test unopened. These are same-seed comparisons,
not independent replications. Do not add complexity unless the original gate passes.

User prediction, supplied before the longer-run results: "Improve training
accuracy, but little else."

## Longer-training outcomes

Both planned runs completed their full update budgets. No further runs launched.

| Updates | Training seconds | Training pairs | Unseen role pairs | Unseen order pairs | Both unseen pairs | All unseen individual |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,000 | 74.53 | 166/168 (98.8%) | 64/84 (76.2%) | 154/168 (91.7%) | 68/84 (81.0%) | 92.6% |
| 5,000 | 184.80 | 168/168 (100.0%) | 64/84 (76.2%) | 137/168 (81.5%) | 69/84 (82.1%) | 89.6% |
| 10,000 | 376.64 | 168/168 (100.0%) | 65/84 (77.4%) | 159/168 (94.6%) | 67/84 (79.8%) | 93.3% |

Individual accuracy at 5,000 updates: roles 88.1%, order 89.6%, both 91.1%.
At 10,000: roles 88.7%, order 97.3%, both 89.9%. Neither run passed the original
gate (>=95% training pairs; >=95% individual and >=90% pairs in each unseen group).
The 5,000-update run failed all three unseen gates; 10,000 passed order only.

The user prediction was broadly supported: perfect training fit, little improvement
on unseen roles. More updates did not consistently improve generalization. At 10,000,
roles gained one correct pair, order gained five, and joint holdout lost one relative
to 2,000. This does not establish that all longer training or all architectures fail.
Same seed and settings do not guarantee bitwise identical MPS training trajectories;
these fresh runs are a controlled budget comparison, not checkpoints from one trajectory.

New training / fit snapshots:
- `mini-world-train-20260925T101041Z-fcea9b` / `mini-world-fit-20260925T101413Z-f48f62`.
- `mini-world-train-20260925T101423Z-522602` / `mini-world-fit-20260925T102110Z-30bece`.

All 61 tests passed. All snapshot input, checkpoint, result, and fit-example hashes
verified; non-budget settings, source, tokenizer, and data match the original run.
Saved dev and training-fit predictions independently rescored; each strict reload
matched its first 16 answers. Both new runs ended with zero live MPS tensor bytes
and 365,264,896 driver bytes (~348 MiB); these are end readings, not peaks.
Final test remains unopened. [Full comparison and errors](records/carrier-curriculum-longer.json).

Decision: remain at stage 1; no drops, distractions, or automatic further training.
Next proposed experiment: one fresh seed-43 replication at the 5,000-update /
300-second budget, changing only initialization/shuffle seed, to test whether
the role-specific weakness persists despite perfect training fit. Keep every
holdout and gate unchanged. This replication has not been run.

## Seed-43 replication protocol (before results)

September 25, 2026: one fresh run, seed 43, 5,000 updates / 300 training seconds
(supervisor adds 180 seconds and 30-second stop grace). Compare to seed 42 at
5,000 updates. Only the seed and configuration name change; seed controls both
initialization and shuffled batch order, so their separate effects cannot be
identified. All source, data, tokenizer, model, optimizer and gates remain fixed.

Hypothesis: perfect training fit can coexist with incomplete role generalization
across seeds. Measure training and dev pair accuracy, individual accuracy, and
per-role scores; inspect which errors are shared or different. Original gate:
>=95% training pairs, and >=95% individual plus >=90% pairs in EACH unseen group.
No automatic additional runs, no final-test access, and no complexity added on
failure. Two seeds only provide a small replication check, not a variance estimate.

User prediction before results: "Most pairs become reliable."

## Seed-43 outcome

Completed 5,000 updates in 182.30 training seconds. New run:
`mini-world-train-20260925T103202Z-e246a0`; fit diagnostic:
`mini-world-fit-20260925T103518Z-d8d445`. Config:
`experiments/carrier-curriculum-5000-seed43.json`.

| Group | Seed 42 individual | Seed 43 individual | Seed 42 pairs | Seed 43 pairs |
| --- | ---: | ---: | ---: | ---: |
| Training | 336/336 (100%) | 336/336 (100%) | 168/168 (100%) | 168/168 (100%) |
| Unseen roles | 148/168 (88.1%) | 165/168 (98.2%) | 64/84 (76.2%) | 81/84 (96.4%) |
| Unseen order | 301/336 (89.6%) | 304/336 (90.5%) | 137/168 (81.5%) | 136/168 (81.0%) |
| Both unseen | 153/168 (91.1%) | 157/168 (93.5%) | 69/84 (82.1%) | 73/84 (86.9%) |
| All unseen | 602/672 (89.6%) | 626/672 (93.2%) | 270/336 (80.4%) | 290/336 (86.3%) |

Seed 43 passed training and unseen-role gates, but FAILED unseen-order and joint
gates. Stage 1 remains incomplete. The user's prediction was supported for roles,
not for reliable performance across all groups. No additional training or
complexity was added after this one replication.

Role-only individual scores, seed 42 -> 43: Maya/Leo 36/36 -> 33/36;
Leo/Nora 36/36 -> 36/36; Nora/Sam 36/48 -> 48/48; Sam/Maya 40/48 -> 48/48.
Every one of the 20 seed-42 role errors was fixed, with three new errors on
Maya/Leo. Shared error counts: roles 0, order 17, joint 3. The identity-specific
failure is therefore not fixed across these two seeds. Perfect training fit
still does not ensure robust setup-order generalization. This is two seeds,
not enough to establish a typical success rate or separate initialization from
shuffle effects. MPS execution is not guaranteed bitwise reproducible.

Verification: 61 tests pass; all snapshot input/checkpoint/result/fit-example
hashes verified; all source/data/tokenizer and non-seed settings match seed 42.
Both dev and training-fit predictions independently rescored; checkpoint reload
matched 16 answers. Zero live MPS bytes at completion, 365,264,896 driver bytes
(~348 MiB, end reading not peak). Original final test untouched. Evidence:
[seed comparison, role breakdown and errors](records/carrier-curriculum-seed43.json).

Next proposed change: a separate training-data variant with an additional legal
setup order (other person moves, carrier moves, object placed), retaining the
current training order too. Keep the evaluation's place/carrier/other setup order
and all reserved role combinations excluded from training, and preserve exact
existing dev examples. Predeclare a matched-budget comparison at seeds 42 and 43
and rerun leakage/replay checks before any training. This experiment is proposed,
not implemented or queued; do not add drops or distractor padding yet.

The proposed setup-order comparison is now complete. See
[the separate protocol and outcomes](CARRIER_ORDERS.md): both seeds improved
overall but neither passed every gate; seed 43 also has incomplete training fit.
