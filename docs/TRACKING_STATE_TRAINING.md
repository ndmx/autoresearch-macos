# Supervised holder and location training with continuation

Protocol declared before results, September 25, 2026. User authorized training
explicit intermediate states and faithful checkpoint continuation. No RL or
automated mistake-practice loop in this step. General assistant remains separate.

Use unchanged carrier-orders-v1 training/dev rows and the checked teaching pack.
Target: Holder, Holder room, Answer. Train on all target tokens plus stop, masking
prompt/pad tokens. Prompt never includes the correct holder or state labels. Dev
generation is greedy and consumes the model's OWN intermediate outputs. Strict
three-line parser; malformed text is an incorrect answer. Report holder, room,
all-field and final-answer correctness separately, plus both-correct final-answer
pairs. This is explicit supervised state prediction, not proof of internal reasoning.

Exactly two full experiments: seeds 42 and 43, 5,000 total updates each, same
3.54M model, data, AdamW 0.001, batch16. Each runs as 2,500 updates (300 training
seconds max) then a new immutable child snapshot resumes to 5,000 total (another
300 training seconds). Supervisor allows an additional 300 evaluation seconds
plus 30-second stop grace per stage. Output cap32 accommodates the longer target;
context512, no truncation. Compare to each seed's existing 5,000-update answer-only
run on IDENTICAL stories. Target and prompt instruction change together. This is
update-matched, not token/compute-matched: state supervision has more target tokens.
Report supervised tokens and timing, and every outcome; no adaptive extensions.

Original gate retained: >=95% training final-answer pairs; each dev group >=95%
individual final answers AND >=90% pairs. Also report all-field accuracy; do not
claim verified intermediate reasoning merely because final answers pass. Both
seeds must meet original gates to call the change reliable across tested seeds.

Before full runs: loss-mask/parser tests; exact CPU serialized-resume equivalence
including Adam states, next batches and dropout RNG; short MPS pipeline smoke
with two updates and a resume to four. Smoke scores are not learning evidence.
No model from that smoke is used as the full-run initialization.

Continuation saves weights, Adam moments/step counters, CPU/MPS RNG, Python RNG,
sampler shuffle state and cursor, total updates and supervised tokens. Fingerprint
locks source/runtime/model/optimizer/data/tokenizer/target/seed. Only run name and
update/time cap may change; legacy inference-only checkpoints are rejected. Every
resume uses a new snapshot and verifies all parent hashes, every dev generation
before updates, and the expected first batch. Checkpoints are written at each
bounded stage end; arbitrary interruption mid-stage does not save its progress.
No scheduler/AMP state is needed because neither is used. GPU bitwise numerical
reproducibility is not promised. Final test untouched, all outcomes kept locally.

## Outcome

All planned stages completed. Each seed trained fresh to 2,500 updates, then
continued from its saved training state to 5,000. No extra runs, RL, automated
mistake mining, or assistant-model changes were made.

Both-correct FINAL-ANSWER pairs on identical development stories:

| Group | Seed 42 answer-only | Seed 42 state targets | Seed 43 answer-only | Seed 43 state targets |
| --- | ---: | ---: | ---: | ---: |
| Training | 100% | 100% | 88.4% | 100% |
| Unseen roles | 80/84 (95.2%) | 38/84 (45.2%) | 84/84 (100%) | 63/84 (75%) |
| Unseen order | 165/168 (98.2%) | 168/168 (100%) | 142/168 (84.5%) | 168/168 (100%) |
| Both unseen | 69/84 (82.1%) | 37/84 (44.0%) | 81/84 (96.4%) | 63/84 (75%) |
| All unseen | 314/336 (93.5%) | 243/336 (72.3%) | 307/336 (91.4%) | 294/336 (87.5%) |

Overall individual final-answer accuracy fell from 96.1% to 86.2% (seed 42)
and from 95.7% to 93.75% (seed 43). Both state models pass training/order gates
and FAIL roles/joint. Neither passes stage 1. Keep the prior answer-only runs
as comparison models; this state-target approach is not an accuracy improvement.

Intermediate-state scores over 672 dev stories:

| Metric | Seed 42 | Seed 43 |
| --- | ---: | ---: |
| Valid three-line output | 672/672 | 672/672 |
| Holder correct | 648/672 (96.4%) | 672/672 (100%) |
| Holder room correct | 579/672 (86.2%) | 630/672 (93.75%) |
| All fields correct | 557/672 (82.9%) | 630/672 (93.75%) |
| Generated room agrees with generated answer | 672/672 | 672/672 |

Both models generate all fields correctly on every training story. Valid,
self-consistent generated steps do not establish correct tracking. In one seed-42
error Maya picks up a key in the kitchen, then Leo moves to the garden. The model
outputs `Holder: Maya`, `Holder room: garden`, `Answer: garden`. It identifies the
holder but uses the other person's destination. Ground truth remains kitchen.

Training seconds across both stages: 216.98 (seed 42), 213.42 (seed 43). Supervised
tokens: 1,439,998 / 1,440,008 versus answer-only 239,998 / 240,004, roughly sixfold.
Same updates/story presentations, not equal target-token compute. Longer targets,
prompt changes and different token loss weighting are part of this intervention;
these trials do not show that explicit reasoning or RL generally cannot help.
At 2,500 -> 5,000, seed 42 dev pairs went 245/336 -> 243/336, seed 43 stayed
294/336. Continuation worked but did not improve generalization in these trials.

## Continuation and verification evidence

72 tests pass. The serialized CPU continuation test includes dropout and shows
exact weights, Adam moments/step counters, shuffled batches and torch RNG match
an uninterrupted run. GPU smoke used two updates, then resumed to four; Adam
steps advanced 2 -> 4, weights changed, all 672 initial dev generations matched
its parent, and the first resumed batch matched the parent's saved next batch.
[Smoke record](records/tracking-state-resume-smoke.json).

Full runs have verified Adam steps 2,500 -> 5,000, changed weights, matching batch
cursor/update counts, and all 672 parent/child dev generations match BEFORE new
updates. All parent/child source, input and output hashes verified. Training/dev
predictions independently rescored; each saved checkpoint strictly reloaded with
16 matching raw generations. Baseline data/model/optimizer settings checked.
Final test untouched. This does not claim bitwise deterministic GPU execution.

Snapshots:

- Seed 42 stage 1: `tracking-state-20260925T112456Z-c5caac`; continuation:
  `tracking-state-20260925T112802Z-9ac567`.
- Seed 43 stage 1: `tracking-state-20260925T113039Z-1c4a40`; continuation:
  `tracking-state-20260925T113335Z-f44d76`.
- Smoke: `tracking-state-20260925T112315Z-8008b9` ->
  `tracking-state-20260925T112357Z-ac82d3`.

Final end memory: zero live GPU tensors in both continuations; driver allocation
680,640,512 bytes (seed42), 609,845,248 (seed43). These are end readings, not peaks.
Source code: `tracking_state.py`, `training_continuation.py`,
`scripts/train_tracking_state.py`. No changes to the old answer-only runner or
completed snapshots. Local changes remain uncommitted. Full machine-readable
[comparison, state scores, errors and hashes](records/tracking-state-result.json).

## Decision and proposed next task

Retain checkpoint continuation and the stricter state diagnostics. Do not promote
this target format as a better model or proceed directly to RL. Next design a
small auxiliary person-location curriculum drawn ONLY from allowed training
stories/prefixes: learn to update a named person's room before composing it with
object ownership. Audit prefix/story grouping and keep the existing dev/final
holdouts out of training. Predeclare its scope and comparison before running it.
This is proposed, not implemented. The automated practice/reward loop is still
future work; evaluation mistakes must not simply be copied into training.

The subsequent [event-by-event trace experiment](TRACKING_EVENT_TRACES.md) is now
complete. It preserves these runs as baselines and did not improve reliability.
