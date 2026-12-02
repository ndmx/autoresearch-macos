# Broader story-data and training-scale experiment

September 25, 2026. User authorized broader data with the20M architecture unchanged.
Hypothesis: a larger, more varied story sample improves unseen-story modeling and
coherence more than repeating the pilot corpus. Fixed design before results.

## Data contract

Pinned TinyStories GPT4 revision f54c09fd23315a6f9c86f9dc80f725de7d8f9c64; source card
and raw byte windows retained, CDLA-Sharing-1.0. Fetch64 evenly spaced1MiB windows
across the2,227,753,162-byte training file; cap64MiB bodies, verify every HTTP range.
Discard partial first/last records. This is stratified byte-window sampling, not
uniform document sampling or a representative guarantee. No publisher validation.

Filter60–350 words, complete ending punctuation, no special-token/URL fragments,
no control characters except newline/tab, and no conspicuous repeated5-word phrase
occurring4+ times. Normalize exact duplicates; remove5-word-shingle Jaccard>=.8
near duplicates using a global consistent-order prefix join with exact set checks.
Protect all1,200 original pilot stories from near overlaps before admitting new
records. Then hash-sort accepted new IDs with story-scale-v1 salt: first2,000 become
new validation, next50,000 training; remaining unused. Abort if insufficient data.
Old control remains the exact1,071 original training stories. Existing129-story
validation remains a secondary common stream. Fresh evaluation is frozen before
training; reserved specialist final test remains unopened.

Training-only editorial review:20 smallest SHA256(editorial-scale-v1:ID) stories,
covering records selected before reading. Abort training if sample shows corrupted
serialization, personal contact details or explicit sexual/graphic material. Record
minor prose defects without selectively repairing records. Mechanical filtering
and20 inspected examples cannot certify all stories; not factual ground truth.
Existing8192-token tokenizer remains unchanged; every stored token record checked.

## Training contract

Four fresh19,661,000-parameter GPTs: small/large story-only corpora × seeds42/43.
Same4 layers, width384,3 heads,SL attention,context2048 and original Muon/AdamW
settings. This compares story-corpus packages; unlike earlier mixed experiments neither
arm trains arithmetic or tracking QA. Their scores are separate probes, not claims
of retained skills from parents; these are fresh models, not fine-tuned parents.

Each run1024 updates ×8192 tokens =8,388,608 tokens; checkpoints at256 (2,097,152)
and1024 updates. Original half-budget linear LR cooldown runs over all1024 steps;
intermediate checkpoint has not finished cooldown and is not a separately optimized
short run. Same seed gives identical initialization across arms. Same optimizer,
packing, token budget and schedule. One two-update smoke precedes four sequential
full workers. Training cap1200 seconds excluding checkpoint evaluation; whole-worker
cap1800 seconds. Stop batch on failure; no adaptive extension, seed selection or
hyperparameter sweep. Total full training32Mi tokens. Sample tensor/driver separately.

## Frozen evaluation and decision

At BOTH checkpoints: common new-story validation NLL on65,536 packed targets,
context512, sampler seed0; secondary old-story NLL on16,384 targets with same setup.
Archive exact sampled stream hashes. No own-corpus loss comparisons as evidence.
Reuse old arithmetic/tracking token loss (2048 targets each), all98 arithmetic
and240 tracking QA prompts with previous exact scoring/16-token cap. Primary math
38 IDs unchanged. These task probes have no training supervision in either arm.

Generate eight fixed prompts ×96 greedy tokens (stop BOS/EOS1, not newline), stored
at each checkpoint. First four are the prior fox-box, lost-ball, rainbow, hurt-bird
prompts; add: "A rabbit promised to return a borrowed umbrella before sunset.",
"Two friends built a small boat, but it sank when they put it in the pond.",
"Nina found a seed in her pocket and decided to plant it beside the door.",
"A young bear heard a strange noise outside its cave and went to investigate."
Review all32 FINAL completions with arm/seed labels hidden, grammar/coherence/
nonrepetition0–2 each; incomplete endings alone not penalized. Consistency of
characters/events and sensible progression matter, not just grammatical sentences.
One reviewer/four models/eight prompts is illustrative, not a general benchmark.

At8.4M tokens BOTH seeds must have large-corpus new-story NLL at least10% lower
than small, and mean coherence at least0.5/2 higher with no lower grammar or
nonrepetition means, to call this a promising language improvement. Separately,
coherence milestone: at least6/8 stories per large model score2/2 coherence AND
at least6/8 score2/2 grammar. Do not claim useful assistant, arithmetic learning or
broad intelligence. Report2.1M→8.4M loss trajectories without averaging seed failures.
If gates fail, preserve evidence and stop, not automatically increase compute.

Reload all saved checkpoints, reproduce losses/generations and hashes, verify
budgets/paired starting weights and untouched source corpora. Everything local;
no commits/pushes; data/checkpoints are ignored and need separate backup.

## Preflight complete

Dataset50,000 train/2,000 validation;11,586,717/462,341 tokens. All52,000 token
records and source selection regenerated;136 data files verified. Filters removed
1,195 exact/protected records,2,666 length/ending failures and216 conspicuous
repetition cases. No additional Jaccard>=.8 duplicates among remaining candidates.
20-story editorial review retained the noisy research corpus under declared policy.
147 tests pass. Two-update smoke `story-scale-20260925T165155Z-078e7f` passed
checkpointing, all evaluation paths and generation. No prediction received before
full training launch. Source card identifies the selected GPT4-only version.

Scope clarification at launch: this is a corpus-package comparison. The larger
arm differs in count, source coverage and repetition filtering; it does not isolate
record count alone. Both arms are story-only with matched architecture/compute.
Full batch snapshot: `story-scale-20260925T165227Z-84d6fa`.


## Completed result

All four runs completed at the fixed 1,024 updates / 8,388,608 tokens each.
Total training exposure: 33,554,432 tokens. Same initial weights within each seed.

| Corpus | Seed | New-story loss at 2.1M | At 8.4M | Final batch training loss |
|---|---:|---:|---:|---:|
| 1,071 stories | 42 | 3.4363 | 4.5618 | 0.0481 |
| 50,000 stories | 42 | 1.9975 | 1.5009 | 1.3925 |
| 1,071 stories | 43 | 3.4343 | 4.5832 | 0.0430 |
| 50,000 stories | 43 | 2.0296 | 1.5135 | 1.4614 |

At the matched final budget, broader-data loss is 67.10% / 66.98% lower.
Both small-corpus models overfit: training loss falls while held-out loss rises.
Both broader-data models improve on held-out loss with additional training.
The new evaluation stream is 65,536 targets, spanning 283 emitted stories including
its final buffer, not all 2,000 validation stories. Larger seed42 encountered
36,195 distinct training stories including its final buffer; each control cycled
through all 1,071. Training/evaluation context lengths differ, so their absolute
loss gap alone is not the overfitting test; the worsening common held-out trajectory is.

All32 final continuations were rated in shuffled hash-label order before opening
the arm/seed key. Grammar/coherence/nonrepetition means, each out of2:

| Corpus / seed | Grammar | Coherence | Nonrepetition | Fully coherent / 8 |
|---|---:|---:|---:|---:|
| Small42 | 0.125 | 0 | 1.375 | 0 |
| Large42 | 2 | 0.625 | 0.875 | 1 |
| Small43 | 0.5 | 0 | 1.25 | 0 |
| Large43 | 1.75 | 0.375 | 0.5 | 0 |

**The full acceptance gate fails.** Both pass loss and grammar, but both regress
on nonrepetition; seed43 also misses the required0.5 coherence gain. Neither meets
the6/8 fully coherent milestone. Retain these as evidence of improved language
modeling and grammar, not an accepted storyteller or general model replacement.
A coherent example has the fox take its box to a park and open it to find a balloon.
Other outputs forget the lost ball/umbrella/seed premise, confuse actors, or loop.
All samples remain in the review record; no cherry-picked showcase claim.
Single-reviewer/eight-prompt ratings are illustrative, not a strong blinded benchmark.

Arithmetic is0/38 primary and tracking0/240 for every checkpoint; these fresh
story-only models received no QA training. This says nothing about retention of
skills from previous mixed-data models, which were not the starting checkpoints.
Existing tiny and3M specialist weights remain unchanged; original final test unopened.

Training times small42/large42/small43/large43:494.99/511.46/531.60/496.82 seconds,
excluding evaluation. Maximum sampled driver5.432GB, live tensors0.189GB; after
reference cleanup live tensors0, driver0.625GB before process exit. Not transient peaks.

## Next proposed task

No further training is queued. Freeze these checkpoints and run one bounded,
predeclared greedy-versus-nucleus-decoding comparison on fresh story prompts,
reporting every sample across both model seeds and several fixed sampling seeds.
Check repetition and premise consistency separately; do not select the best sample.
This changes inference, not learned weights. It can distinguish whether greedy
selection contributes to loops before choosing targeted training for persistent
story errors. It cannot establish general reasoning or cure learned contradictions.
[Holtzman et al.](https://arxiv.org/abs/1904.09751) motivates testing decoding as a
factor; it does not establish that sampling will solve this model's weaknesses.
Do not start another broad-data or architecture sweep based on the loss gain alone.


## Verification and artifacts

147 tests pass. Independently verified216 source/input/output hashes, rebuilt all
four training streams, checked optimizer counters/budgets/paired initial weights,
and reloaded all8 checkpoints to reproduce2,704 QA outputs,64 story continuations
and32 loss values. Dataset verification separately regenerated52,000 token records
and checked136 files. All workers and replay exited normally; no jobs remain.

[Replay audit](records/story-scale-result.json), [review](records/story-scale-story-review.json),
[all final samples](records/story-scale-blind-stories.json), [label key](records/story-scale-story-key.json),
[decision gates](records/story-scale-decision.json), [evaluation streams](records/story-scale-evaluation-streams.json),
[dataset manifest](records/story-scale-manifest.json), [dataset verification](records/story-scale-verification.json),
[editorial audit](records/story-scale-editorial.json), [loss plot](records/story-scale-loss.png).
Completed snapshots remain immutable. Local/uncommitted; ignored checkpoints/data
are not backed up by Git. No further training, publication or specialist-test access.
