# Checked short-continuation curriculum

September 25, 2026. User explicitly deferred precision investigation and returned
to changing supervision. Keep BF16 embeddings and all architecture choices fixed.
No FP32 experiment or inference-time tracker; the GPT must predict the continuation.

## Hypothesis and frozen pilot

Short targets with stable characters, objects and delivery goals may teach local
consistency better than another broad-story block. A symbolic world checks every
training target and three deliberately wrong alternatives; the simulator never
supplies answers to the model at inference. This is supervised training, not RL.

Four scenario families: deliver an already-held object, collect then deliver,
recover an object left behind, and relay through a helper. Targets are two or
three sentences, all legal moves/pickups/handoffs completing the stated goal while
preserving a distractor object. All authored prose templates are reviewed before
training. Narrow literal templates are not general storytelling or broad reasoning.

Training: 3,072 examples (768 per family), fixed names/objects/rooms. Evaluation:
96 new combinations with four whole unordered character triples withheld from
training, plus 96 paired arrangements moving goal/distraction position. All words
and task families remain familiar. Arrangements also use withheld triples; these
192 cases are related, not independent samples. No original specialist final test.

Both 19.66M story parents at 2,048 updates / 16,777,216 tokens, from
`story-continuation-20260925T175635Z-8fc214`, seeds 42/43. Two branches per parent:
- Control: broader-story tokens only.
- Targeted: 50% broader-story input tokens (same first two rows as control), 50%
  short-story input tokens. Short prompts are masked; continuation and stop tokens
  are supervised. Loss is half broader-story mean and half selected-target mean.

128 new updates each, batch 4/context 2,048, 1,048,576 input tokens per branch.
Targeted has fewer supervised tokens; report counts, not a matched-supervision
claim. Fresh identical optimizers, original learning rates × .1 throughout,
Muon momentum .95 and weight decay 0; same starting weights and seeds. This is
fine-tuning with a curriculum/objective package, not exact optimizer continuation.
One sequential worker, 600-second training / 1,200-second worker cap. Both-arm
two-update smoke first. No automatic extra runs, data variants or best-seed choice.

## Evaluation fixed before checkpoint scoring

At parent and final: positive continuation NLL and mean-token NLL preference over
three wrong alternatives (character/object/goal corruption), each checked illegal
or goal-failing. Report per-family and per-corruption wins, strict ties fail, and
all-three-correct rate. This is teacher-forced discrimination, NOT generated-story
accuracy. Measure both held-out sets and 32 fixed training examples separately.

Broader retention: same 65,536 new-story and 16,384 pilot-story validation targets
as previous work; all 16 prior broader prompts, greedy 96 tokens. Also generate
8 fixed held-out short prompts, greedy 64 tokens. Review all parent/final outputs
with model/arm labels hidden using grammar/coherence/premise 0–2. A single reviewer
and reused broad prompts limit the evidence; no general intelligence claim.

Adopt only if BOTH seeds meet ALL: targeted all-three-correct preference rate on
EACH held-out set at least 10 percentage points above control and parent; positive
continuation NLL on EACH set at least 5% below control; both broad NLLs no more
than 2% above parent AND control; broad grammar/coherence/premise means no lower
than parent OR control; broad repeated-four-gram fraction no more than .02 above
either; no empty outputs and mean broad word count >=80% of both. Short generated
coherence/premise means must exceed parent and control by >=.25/2. Report failures
without changing gates. Stop at budget, keep all checkpoints, change no defaults.

Hash data/source/parents/output, rebuild streams and masks, verify optimizer steps,
reload final models and reproduce metrics/generations. Exact GPU training replay
is not promised; saved checkpoint inference must replay. Precision issue remains
recorded separately. Local/uncommitted; ignored data and weights are not Git-backed.


Preflight: 163 tests pass. All eight family/arrangement prose templates reviewed
for actor, object and goal consistency. Initial smoke caught overlapping NumPy
input/target views: replacing targeted rows changed one shared boundary target.
Fixed by copying both arrays before mixing; a three-batch regression test checks
shared rows and prompt/stop masks. Failed snapshot preserved. Both-arm smoke
`short-continuations-20260925T190105Z-b8099a` passes. Dataset records regenerate
exactly; original manifest generator hash retained even though batching code was
fixed later. Every training snapshot records its actual source hashes.
No prediction received before full launch; no changes to gates based on smoke scores.


## Completed pilot and decision

Run `short-continuations-20260925T190214Z-9459f2`. Four branches completed their
128 updates / 1,048,576 new input tokens each. Targeted supervision counts were
684,097/684,080 versus 1,048,576 for each control. No RL, reasoning-trace targets,
inference tracker or precision change. Tiny tracker and other specialist weights
remain unchanged. No default/parent replacement.

[Verified result](records/short-continuations-result.json),
[all 144 generated samples](SHORT_CONTINUATIONS_SAMPLES.md),
[blinded ratings](records/short-continuations-review.json),
[gate decision](records/short-continuations-decision.json),
[small generation diagnostic](records/short-continuations-generation-diagnostic.json).

### Recognition and conditional prediction

Percent preferring the positive continuation over ALL three checked corruptions:

| Evaluation | Seed 42 parent / control / targeted | Seed 43 parent / control / targeted |
| --- | --- | --- |
| 32 training probes | 21.9 / 25.0 / 100 | 12.5 / 15.6 / 100 |
| 96 held-out character combinations | 25.0 / 27.1 / 100 | 16.7 / 16.7 / 100 |
| 96 paired rearranged prompts | 44.8 / 45.8 / 75.0 | 22.9 / 28.1 / 81.3 |

Targeted positive NLL on combinations .00205/.00402 versus control 2.03340/2.13879;
on arrangements .28649/.20598 versus 1.93946/2.05667. Both seeds pass every
predeclared recognition and conditional-loss improvement gate. Remaining contrastive
errors are character corruptions; object and destination-corruption comparisons
reach 100%. Familiar templates/words and restricted corruptions limit this claim.
These are teacher-forced scores, not 100% free-generation correctness.

### Free generation and retained language

In the eight predeclared short-generation prompts per model, both targeted models
exactly generated all four standard-order held-out continuations. Parent and control
models matched none. Rearranged cases: targeted seed42 0/4, seed43 1/4; others 0/4.
This exact-match count is a post-hoc diagnostic on the fixed sample, not an adoption
gate or an estimate over all 192 cases. Inspect the published texts: remaining
mistakes include self-handoffs, the old holder giving away an object left behind,
and delivery without the necessary pickup/helper handoff. These are actual state
violations, not merely alternative valid wording.

Example with held-out triple Maya/Lily/Sam: seed42 correctly writes "Maya walked
to the kitchen. Maya gave the key to Lily." With the same facts rearranged to end
in "Lily held a book," it instead writes "Lily walked to the kitchen. Lily gave
the key to Lily." This supports sensitivity to prompt position; it does not prove
one precise internal mechanism. Both short-generation coherence/premise gates pass,
but neither model reliably follows all arrangements.

| Broader measure | Seed 42 parent / control / targeted | Seed 43 parent / control / targeted |
| --- | --- | --- |
| New-story NLL | 1.414442 / 1.422001 / 1.438347 | 1.427143 / 1.435360 / 1.451200 |
| Pilot-story NLL | 1.346682 / 1.353512 / 1.366922 | 1.346621 / 1.351015 / 1.365750 |
| Coherence, 0–2 | .375 / .6875 / .500 | .500 / .4375 / .4375 |
| Premise, 0–2 | .625 / .8125 / .625 | .500 / .500 / .750 |
| Repeated four-grams | 7.10% / 8.84% / 9.33% | 5.88% / 6.63% / 4.13% |

Both broader-loss retention gates pass: targeted NLL rises about 1.4–1.7% against
parents, below the 2% limit. **Overall adoption fails both seeds.** Seed42 fails
broader grammar/coherence/premise retention versus control and repetition versus
parent; seed43 fails coherence retention versus parent. All outputs nonempty and
broad length gates pass. This is a strict operational gate on a small subjective
sample, not proof of a statistically significant broad-language regression.

All 144 outputs were reviewed with model labels hidden in two shuffled availability
batches before opening the key; distinctive short answers can reveal the treatment.
Parents were rescored alongside these arms, so subjective scores differ from earlier
reviews even though checkpoint outputs replay identically. The scope of retained
language here is broader STORY language, not proven retention of code/math/QA.

### Verification and limits

163 tests pass. 227 input/source/output hashes checked; every data record regenerates,
all four full input/mask streams rebuilt, shared broad rows and starting weights
match per seed, fresh optimizer counters equal128, all four final fingerprints
match. Six parent/final checkpoints reproduce 144 stories, 12 broad loss values,
and all 5,376 candidate continuation scores (6 models ×224 probes ×4 candidates)
to 1e-5 for floats and exactly for strings/decisions. Full training-trajectory
bitwise replay was not performed or claimed. Original final test stays unopened.

Training-only seconds control/targeted: 69.64/73.14 for seed42, 70.68/71.81 for
seed43. Sampled driver max 5.383/5.287 GB; all workers released live tensor memory
to zero. Driver cache remained about .68–.70 GB. These are sampled allocations,
not continuous peaks or a clean throughput benchmark. Completed snapshots remain
immutable; failed smoke190004Z-a10429 retained, corrected smoke190105Z-b8099a passed.

The curriculum taught a useful narrow continuation pattern across new entity
combinations, but broader retention and order robustness are not established.
Keep targeted checkpoints as experimental artifacts. Next proposed task: build a
v2 training-only curriculum with counterbalanced goal/distraction placement and
explicitly necessary pickup/handoff steps; freeze a fresh arrangement holdout and
keep these now-inspected cases as development diagnostics. Preserve broader replay
and generation gates, and compare against the same parents/control budget. Do not
simply train these checkpoints longer or launch v2 automatically. Precision work
remains deferred at user request. All files local/uncommitted; weights/data ignored.
