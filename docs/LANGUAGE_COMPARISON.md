# Matched 20M corpus pilot

September 25, 2026. Authorized return to the separate larger-model experiment.
Predeclared before scoring. Hypothesis: simpler domain-focused data lowers common
story loss and improves task formatting; exact reasoning gains remain uncertain.

## Fixed design

Fresh 19,661,000-parameter GPTs (4 layers, width384, 3 heads, context2048,
SL attention), existing8192 tokenizer, original mixed precision and Muon/AdamW
settings from experiment.json. Old arm: mixed-v2. Curated arm:
small-language-curriculum-v1 (60/20/20 percent story/arithmetic/tracking tokens).
Seeds42 and43 paired from identical initialization. No tracker assistance.

Each run:256 updates ×8192 target tokens =2,097,152 tokens; batch4 ×2048.
Learning rate uses original half-budget linear cooldown to.05, now measured by
update index/(updates-1), rather than elapsed seconds. Momentum .8→.95 over100
updates; Muon weight decay .02×(1-progress). Other settings unchanged. Fresh
optimizer each run. All updates count, including warmup. No adaptive extension.
One two-update smoke precedes the four full runs.600-second training cap per run,
900-second whole-worker cap. Abort the batch on failure; never compare a truncated
arm as matched. Memory is phase/step sampled, not a continuous peak measurement.

## Common evaluation

Both arms use exactly the same streams: each candidate group and each of the four
old domains. Per-stream token NLL on2048 fixed targets, batch1/context512, sampler
seed0. Arithmetic is deliberately repeated to fill this fixed budget; these are
not2048 independent examples. Candidate aggregate =.6 stories+.2 arithmetic+.2
tracking. Old-domain aggregate uses its unchanged.3/.3/.25/.15 mixture. No aggregate
across the two objectives. These short loss samples are pilot measurements.

Greedy answer generation on all98 arithmetic and240 tracking validation examples;
primary arithmetic subset remains the38 fixed novel-unordered-pair IDs. Report
60 reversed-pair-exposed exercises separately. Tracking: per-category exact answer
and both-correct counterfactual pairs. Prompt ends at `Answer:` (no answer supplied).
Maximum16 new tokens; stop on BOS, reserved EOS1, or newline; score the stripped
first line exactly, with no extraction of a lucky number/room from a longer answer.
All raw outputs retained. Old-corpus arithmetic semantic overlap is unknown;
"novel pair" describes the curated split only, not universal novelty.

Four fixed story prompts,64 greedy tokens each. Review anonymized completions
before revealing arm labels: grammar, coherent continuation, absence of repetition,
each0 (fails),1 (mixed),2 (mostly succeeds); incomplete ending alone is not penalized.
Prompts: "Once upon a time, a small fox found a blue box.", "Mia lost her red ball in
the garden. Her friend offered to help.", "The rain stopped, and two children went
outside to look for a rainbow.", "A little bird wanted to cross the river, but its
wing was hurt." This subjective16-completion review is illustrative, not a validated
story-quality benchmark.

## Decision gates

Promising language pilot only if BOTH seeds reduce candidate aggregate NLL by>=10%
and story NLL, without lower mean story rubric total. Task improvement is separate:
>=10 percentage points higher primary arithmetic AND tracking exact accuracy in
both seeds. "Reliable" requires>=95% on each, not merely beating a weak baseline.
Old-domain loss increase>10% prevents recommending a general replacement even if
specialized gates pass. No seed averaging to hide reversals. Failure means retain
old snapshots and diagnose; no automatic longer run or mixture search.

Training-only editorial policy/review: [record](records/small-language-training-review.json).
Retain immutable data with known prose defects; no selectively repaired validation.
The2.1M budget is an early-learning pilot, not evidence of model capacity limits.
Original specialist final test remains unopened. All files/runs remain local.

## Implementation smoke audit

Initial smoke `language-comparison-20260925T160235Z-2db1a0` failed before any
update: imported original optimizer needs train.device_type, normally set by its
main entry point. Adapter now sets it explicitly to MPS. Failed snapshot retained;
no memory failure or outcome-driven model/budget change. Rerun the corrected smoke.

Corrected smoke `language-comparison-20260925T160256Z-0fe9f7` passed two updates,
checkpointing, seven loss streams and short generation. Full batch uses frozen
snapshot `language-comparison-20260925T160315Z-103d8a`; subsequent reporting code
does not alter that snapshot. User prediction: clear gains in stories and correct
answers. Implementation tests:138 passed before the batch.

## Completed results

Four fresh19,661,000-parameter models,2,097,152 tokens each; paired initialization
hashes match for both seeds. Training took128.48/136.95/133.11/131.28 seconds for
old42/curated42/old43/curated43. This is a fresh matched pilot, not a comparison
against the historical longer-trained20M checkpoint.

| Measure | Old42 | Curated42 | Old43 | Curated43 |
| --- | ---: | ---: | ---: | ---: |
| Primary arithmetic |0/38|5/38 (13.2%)|0/38|10/38 (26.3%)|
| Reversed-pair-exposed arithmetic |0/60|13/60|0/60|6/60|
| Tracking answers |0/240|163/240 (67.9%)|0/240|221/240 (92.1%)|
| Both-correct tracking pairs |0/120|45/120|0/120|101/120|
| Story token NLL |4.952|2.619|4.919|2.644|
| Candidate weighted NLL |4.883|2.037|4.947|2.045|
| Old-domain weighted NLL |4.344|9.698|4.320|9.766|
| Illustrative story rubric /6 |0.00|2.50|0.50|3.25|

Lower NLL is better. Candidate aggregate improves58.3%/58.7%; old-domain aggregate
worsens123.2%/126.1%. Both seeds pass the predeclared promising-language and task-
improvement gates, but BOTH fail reliability and general-replacement gates.
Old models scored zero under the exact prompt/answer contract; beating them is a
weak standard. Constant hall scores35% on tracking, but the higher model scores
still do not prove a fully learned tracking algorithm. Seed sensitivity remains.

Story completions are more readable but all remain weak in coherence (none2/2).
Examples include a fox disappearing while its box becomes the actor, and a lost-
ball story interrupted by `The book lies in the hall.` The four-prompt subjective
review supports only a modest illustrative language gain, not polished storytelling.
The review hid arm labels before rating; corpus style was still recognizable.

All1,352 raw task generations,16 story continuations and28 stream losses reproduced
from saved checkpoints.92 source/input/output hashes verified; optimizer counters
and logs confirm256 updates each.138 implementation tests pass. No training during
replay, no tracker assistance, and original specialist final test remains unopened.
No exact normalized full-record overlaps were found between467 candidate validation
records and32,862 old training records; semantic/contained-question exposure remains
unknown, especially for elementary arithmetic.

Maximum sampled MPS driver5.287GB and tensor0.189GB, consistently across runs; no
memory failure. These samples omit transient peaks. The final model_released sample
still has0.173GB referenced tensors before process exit; it is not proof of zero
live memory or a driver leak. Workers run in separate processes and all have exited.

Decision: retain curated checkpoints as promising narrow experimental baselines;
do not replace broader models or claim reliable reasoning. No extra runs queued.
The proposed answer-focused versus full-text continuation experiment has now been
completed: [follow-up results](ANSWER_FOCUS.md). It improved tracking but failed
arithmetic and story-retention gates. Original corpus-pilot evidence remains intact.

[Verified metrics](records/language-comparison-result.json),
[story ratings](records/language-comparison-story-review.json),
[raw story samples](records/language-comparison-blind-stories.json),
[decision gates](records/language-comparison-decision.json),
[overlap audit](records/language-comparison-overlap.json).
