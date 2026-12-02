# Broader-corpus training continuation

September25,2026. User explicitly authorized actual additional training and asked
whether this is meaningful learning or merely checking checkpoints. This is
supervised next-token learning: two existing19.66M models receive1,024 further
optimizer updates each. Evaluation does not change weights. Undertraining is a
hypothesis, not a guaranteed explanation for every story error.

## Fixed contract before results

Parents: large42/43 final checkpoints in story-scale-20260925T165227Z-84d6fa.
Same50,000-story corpus, tokenizer, architecture, precision, batch4/context2048.
Restore exact model AND Muon/AdamW state at step1024 plus CPU/MPS RNG. Reconstruct
and hash the original1,024 batches, then continue the stream at the next token;
do not restart data from the beginning. No new corpus, QA supervision, RL or sampling.

Each seed trains1,024 additional updates ×8,192 tokens =8,388,608 new tokens,
16,777,216 total. Save at512 and1024 additional updates (1536/2048 total).
Restore optimizer moments and counters, but explicitly restart its schedule:
LR fraction of ORIGINAL base rates rises .05→.25 over first64 updates, stays .25
through update512, then falls to .05 by1024. Muon momentum .95; weight decay .005→0;
Adam groups retain original zero decay. This is a specified continuation recipe,
not an uninterrupted longer run with an unchanged original schedule. No LR sweep.
The fixed parent checkpoint is the no-additional-training comparator.

Two-update smoke first; verify optimizer restoration, next-batch hashes, weight
changes and counters. Full workers sequential, training cap1200s each excluding
evaluation, worker cap1800s. Stop on failure/nonfinite loss; no automatic extension.
All parents/source/data hashes checked and preserved. Smoke output not used for
quality selection. No optimizer reset, parent replacement or best-seed choice.

## Evaluation and predeclared decision

Before updates, reproduce each parent's saved common losses and338 QA generations;
also reproduce its16 prior greedy story outputs (eight story-scale, eight decoding).
At parent, +512 and +1024: same fixed new-story65,536-target NLL and pilot-story
16,384-target NLL streams, same QA probes, and those same16 greedy96-token prompts.
These are development diagnostics already inspected, not new blind generalization
tests. Original specialist final test remains unopened. QA was not trained.

Review all64 parent/final stories shuffled with checkpoint/seed labels hidden;
include every sample. Grammar/coherence/premise0–2 using STORY_DECODING rubric,
cutoff alone not penalized. Measure completion-only repeated4-gram fractions and
lengths. Ratings single-reviewer/16 prompts, illustrative rather than strong blindness.
Intermediate samples retained but not used to select final checkpoint or score gates.

Call this a useful story-quality improvement only if BOTH model seeds at final:
- Common new-story NLL at least5% lower than parent.
- Mean coherence improves by at least .25/2.
- Mean grammar and premise do not decrease.
- Mean repeated4-gram fraction increases by no more than .02 absolute.
- No empty stories and mean word length at least80% of parent's.
Separate reliability milestone: at least12/16 final stories score2 on all three
rubric dimensions jointly per model. Loss-only improvement is reported as such.
If gates fail, stop and retain evidence; no adaptive extensions or relabeling success.

Independent replay: reload all four new checkpoints, reproduce common losses,
QA and story token outputs, verify1,536/2,048 optimizer counters and rebuilt full
streams. Verify new weight hashes differ from parent. Report sampled tensors/driver,
not continuous peak guarantees. Local/uncommitted; ignored weights/data not Git-backed.


Preflight: user predicts clear gains in consistent stories. Two-update smoke
`story-continuation-20260925T175552Z-e1fc16` passed exact optimizer restore,
parent-stream hash, changed weights and1,026 optimizer counters. Fixed full budget
will be run once per parent; smoke is not a quality trial.


## Completed result

Full run `story-continuation-20260925T175635Z-8fc214`: each model completed1,024
new updates,8,388,608 additional tokens,2,048 total optimizer steps and16,777,216
total tokens. Both encountered all50,000 training stories. Weights changed; parent
weights and optimizer moments reproduced exactly before the new updates.

| Seed | Parent story NLL | +512 updates | +1024 updates | Final improvement |
|---|---:|---:|---:|---:|
| 42 | 1.500870 | 1.467398 | 1.414442 | 5.76% |
| 43 | 1.513487 | 1.478039 | 1.427143 | 5.70% |

These common-stream held-out gains pass the5% loss threshold in both seeds.
All64 parent/final samples rated before opening checkpoint/seed labels:

| Seed | Grammar parent→final | Coherence | Premise | Repeated4-grams | Joint full /16 |
|---|---:|---:|---:|---:|---:|
| 42 | 2→1.9375 | .625→.250 | .4375→.375 | 7.061%→7.095% | 1→0 |
| 43 | 1.875→1.875 | .3125→.625 | .3125→.4375 | 9.994%→5.880% | 0→1 |

Rubric means out of2, repetition is mean completion-only repeated4-gram fraction.
No empty samples; mean word lengths42 66.50→64.81,43 64.31→64.25 pass retention.
Seed43 passes the useful-improvement gate; seed42 fails coherence, grammar and
premise retention. **Overall two-seed gate FAILS.** Neither reaches12/16 fully
successful stories. User prediction of clear gains in consistent stories is not
supported across both seeds. Do not select only seed43 or claim reliable improvement.

Some actual passages improve: seed43 now repairs the broken bridge coherently.
Other outputs still abandon borrowed-scarf/planting goals or confuse characters.
A coherent parent fox/box story is replaced by a tree-climbing diversion in seed42.
Keep all results as evidence, not an automatic replacement for both parents.
Single-reviewer ratings on previously inspected development prompts are limited;
parent text can be recognized even with labels hidden. Not a fresh blind benchmark.

Arithmetic and tracking probes remain0 exact answers; neither was trained in this
story-only phase. Existing specialist weights unchanged. The result establishes
better token prediction under this specific continuation recipe, not reliable story
reasoning, a general assistant, or proof that all further training would fail.

## Verification and stopping point

155 tests pass.212 input/source/output hashes independently verified. Rebuilt the
entire2,048-step stream per model, checked parent stream hashes, optimizer moment
fingerprints,1,536/2,048 Adam counters, token budgets and changed model hashes.
All four new checkpoints replay1,352 raw QA outputs,64 story outputs and16 losses.
Before training, both restored parents additionally reproduced676 QA outputs,
32 stories and8 losses. Saved parent/new checkpoints and corpus packs unchanged.

Training523.33/510.52seconds, excluding evaluation. Max phase-sampled driver5.437GB,
live tensors.1795GB; after cleanup0 live tensors/.6306GB driver before exit.
Not continuous transient peaks. Two-update smoke succeeded; no failed training runs.
All workers/replay exited; no further runs queued. Local/uncommitted, ignored
checkpoints/data require separate backup. Original specialist final test unopened.

[Replay audit](records/story-continuation-result.json),
[decision gates](records/story-continuation-decision.json),
[all readable samples](STORY_CONTINUATION_SAMPLES.md),
[review ratings](records/story-continuation-story-review.json),
[shuffled samples](records/story-continuation-blind-stories.json),
[label key](records/story-continuation-story-key.json).

## Next concrete task

Design a small, verified short-continuation curriculum targeting one capability:
keep actors, objects and the stated goal consistent across a few sentences. Use
legal simulator trajectories to check simple event consequences, then render prose;
the simulator's correctness does not itself certify language quality. Keep broad
story rehearsal and explicit retention checks. Freeze structurally held-out cases
and success criteria before any new fine-tuning. This is a proposed targeted-data
intervention, not another automatic generic continuation or a guaranteed solution.
Retain both8.4M parents as common baselines; do not select a favorable model seed.
No new curriculum or training run has been started in this phase.
