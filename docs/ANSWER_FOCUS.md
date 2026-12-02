# Answer-focused fine-tuning versus full-text continuation

September 25, 2026. User authorized the proposed comparison. Protocol fixed before
new results. Hypothesis: emphasizing QA answer errors improves exact arithmetic
and preserves tracking without sacrificing story modeling. This is supervised
weight training, not RL, generated-reasoning training, or tracker assistance.

## Matched design

Parents: curated42/43 from `language-comparison-20260925T160315Z-103d8a`, each already
trained256 updates/2,097,152 tokens. Same19,661,000-parameter GPT and8192 tokenizer.
Two branches per parent: `full` and `focus`. Copy identical parent weights;
fresh identical Muon/AdamW optimizer states in both branches (not an exact optimizer
resume). Same original hyperparameters except all base learning rates ×0.1, with
half-budget linear cooldown to.05 of that rate; momentum .8→.95 over100 updates,
weight decay .02→0. No warmup sweep or adaptive extension.

Each branch128 updates ×8192 input/target positions =1,048,576 additional tokens;
batch4/context2048. Same immutable60/20/20 story/arithmetic/tracking mixture;
sampler seed=parent seed+1000. Input/target stream hashes must match across branches.
Selected supervised positions differ by design and are counted separately.
One two-update smoke of EACH objective precedes four sequential full runs.
600-second training/900-second worker caps. Stop batch on any failure; no unmatched
or truncated arm accepted. Memory sampled per step/phase, not continuous peaks.

Full loss: ordinary mean token cross-entropy, unchanged from the previous runner.
Focus loss: .6×mean story-token loss +.2×mean arithmetic ANSWER/stop loss +.2×mean
tracking ANSWER/stop loss. QA prompt losses receive zero direct weight; their
representations still receive gradients through attention to answer predictions.
Each QA prompt ends exactly at `Answer:`; tokenization must preserve that prefix.
Train on remaining answer tokens and the following document BOS as a stop token.
BOS target is attributed to the preceding document's domain. Story tokens remain
fully supervised. No data/token order, examples, architecture or labels change.
This tests masking plus per-domain loss normalization; not just an unnormalized
mask that would leave stories dominating nearly all remaining supervised tokens.

## Evaluation and gates

Reuse all seven exact prior loss streams (2048 targets each),98 arithmetic prompts
(38 primary novel-unordered-pair,60 reversed-pair-exposed),240 tracking prompts/
120 counterfactual pairs, and four fixed64-token greedy story prompts. Same
16-token answer cap, BOS/EOS/newline stopping, stripped first-line exact scoring.
No held-out labels used for training. Original specialist final test stays unopened.
These development sets have informed prior choices; results are not a fresh final
assessment of generalization. Arithmetic subset is small, and novelty refers only
to the curated split. Do not select a seed, extend training or change these gates.

For BOTH seeds, prefer focus only if:
- Primary arithmetic beats full by at least2/38 answers and beats its own parent
  by at least2/38 (5.26 percentage points).
- Tracking and both-correct pair counts are no lower than full OR parent (must
  meet the maximum of the two counts, so one improvement cannot hide a regression).
- Story NLL rises no more than5% against parent AND full.

Absolute reliability remains>=95% arithmetic AND tracking in both seeds. Old-domain
losses are reported separately; this experiment does not claim to restore broad
coverage already lost in the curated-only comparison. Fresh-process checkpoint
replay, paired initial hashes, input hashes, masks and optimizer steps are verified.

Story generations are retained and reviewed with the prior grammar/coherence/
nonrepetition0–2 rubric with branch labels hidden. They are illustrative; story NLL
is the predeclared retention gate. Review does not override failing task gates.
All outcomes are retained. If focus fails, do not claim it improves on ordinary
continuation; diagnose the measured tradeoff before choosing another training step.

## Smoke and preflight

Smoke `answer-focus-20260925T163037Z-6ec662` passed both objectives, two updates each.
Initial weights, input/target hashes and masks match; both checkpoints/evaluation
paths work. All128-step token streams for both seeds were independently checked
against the original loader, and every batch has supervised examples in all three
domains.143 tests pass. No prediction received before the smoke.

## Completed result: reject as an overall upgrade

Run `answer-focus-20260925T163114Z-bc593a`; all four branches completed128 updates,
1,048,576 additional input tokens each (384 total updates/3,145,728 total tokens).
Fresh optimizer counters128 verified. Paired input/target hashes, metadata masks,
initial parent weights and data exposure match. No user prediction received before
scoring. No additional training or seed selection followed the outcome.

| Measure | Parent42 | Full42 | Focus42 | Parent43 | Full43 | Focus43 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary arithmetic /38 |5|4|3|10|5|3|
| Exposed arithmetic /60 |13|18|24|6|5|5|
| Tracking /240 |163|204|222|221|221|223|
| Both-correct pairs /120 |45|87|102|101|102|103|
| Story NLL |2.619|2.831|2.817|2.644|2.845|2.834|
| Illustrative story rubric /6 |2.50|2.00|2.25|3.25|3.00|2.50|

Focus tracking reaches92.5%/92.9%, beating full85.0%/92.1%. This is a repeatable
scoped gain, although the second seed gain is only2/240 stories. Both-counterfactual
pair counts also increase. Primary arithmetic falls to3/38 (7.9%) in BOTH focused
branches, below full and parents. The exposed arithmetic gain is seed42-only;
do not describe it as robust arithmetic improvement across seeds.

Focus story NLL is slightly BETTER than full by0.50%/0.41%, but worse than parent
by7.57%/7.18%. Full also worsens against parent by8.12%/7.62%. Both methods therefore
fail the5% parent retention limit. Focus passes tracking gates and fails arithmetic,
story retention and absolute reliability gates in both seeds. Reject the proposed
overall upgrade; do not replace original curated baselines or select a seed to
hide failures. Retain focused checkpoints as tracking-specific research evidence.

Review of all16 branch-label-hidden story completions found continued broken
syntax, confused actors, missing causal steps and repetition; none scored2/2 for
coherence. The subjective mean does not override objective gates. Old-domain
weighted NLL remains poor (full/focus42:10.176/10.181;43:10.394/10.384), above parents
9.698/9.766. This does not restore broad coverage.

### Verification and resource use

143 tests pass.96 source/input/output hashes verified. Checkpoint replay reproduced
all1,352 raw QA outputs,16 story generations and28 loss-stream values. Rebuilt both
128-step packed streams, checked exact agreement with the original loader, answer
boundaries, supervision counts, parent fingerprints, and optimizer counters.

Per-seed input domains contain about629k story,210k arithmetic and210k tracking
positions. Focus directly supervises681,239/681,249 positions, including44,934/
44,937 arithmetic answer/stop tokens and7,178 tracking answer/stop tokens; full
supervises all1,048,576 positions. The60/20/20 normalized loss weights compensate
for this difference. Same input-token budget does not mean same supervised-token
count or identical runtime. Training seconds:61.82/71.67 (full/focus42),62.12/67.19
(full/focus43). No throughput claim against fresh-pretraining runs.

Maximum sampled driver5.2875GB and live tensors0.1890GB; no memory failure. Clearing
retained Python references and collecting garbage returns live tensors to0 before
worker exit; driver still holds roughly0.54GB at that point. Separate processes
have all exited. This is not continuous peak measurement or proof about every
Metal allocation. All old snapshots/checkpoints are unchanged. Original final test
unopened; no commits/pushes; ignored data/weights remain local without Git backup.

Next concrete task, not queued: measure training-set arithmetic exact answers for
the frozen parent/full/focus checkpoints, alongside the existing38 primary cases,
stratified by operation and operand coverage. Establish training-fit versus transfer
failure before choosing new data or training. No automatic longer run or mixture sweep.

[Verified result](records/answer-focus-result.json),
[decision](records/answer-focus-decision.json),
[story review](records/answer-focus-story-review.json),
[raw story samples](records/answer-focus-blind-stories.json).
