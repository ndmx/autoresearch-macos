# Curated language and frozen tracking pilot

Protocol declared September 25, 2026, before new model results.
User authorizes dataset downloads/mixing and predicts: "Better data alone is enough."

## Hypothesis and comparison

More varied, simulator-checked training improves the 3,539,012-parameter GPT's
transfer. A separate event extractor plus the frozen 562-parameter tracker may
improve whole-story accuracy further. These are two separate claims.

Six fresh runs: three arms, seeds 42 and 43. Original-data direct-answer arm uses
only the existing 672 carrier-orders training stories. Curated direct-answer arm
uses 672 new stories (336 counterfactual pairs), lengths 7/10, three setup orders,
three authored phrasings per action including canonical wording. Hybrid arm
learns event extraction from those same curated stories; the existing tracker
checkpoint is frozen. All arms use the same visible entity schema. No existing
checkpoint is overwritten or continued. This evaluates a curation bundle, not
which individual data change caused any improvement.

All GPTs: existing tokenizer, 2 layers, width 128, FP32, AdamW .001, no weight decay,
batch 16, clipping 1. Each gets 2,000 updates with a 180-second training cap and
600-second additional evaluation allowance. Same-update comparison, not equal
FLOPs or target tokens: extraction has shorter inputs and longer targets. Report
actual time, updates, target tokens and sampled MPS live/driver allocations.
One 20-update pipeline smoke per arm precedes full runs; no adaptive extra runs.

## Data separation and scoring

New development suite: 24 counterfactual pairs in each of five groups: familiar
wording/order at length 10; held-out wording; held-out setup order; both;
and length 15 with familiar wording/order. All variants of an underlying event
trajectory stay together. Training and development share no exact canonical
trajectory. Held-out phrase templates never appear in training. Names remain
Maya/Leo/Nora/Sam, objects key/book, rooms kitchen/garden/hall: unseen-name
transfer is NOT tested. Moves, initial placement, one legal pickup only; no drops,
pronouns, ambiguous/illegal instructions, or unrestricted natural language claim.
The original reserved final test remains unopened. Generated development is
visible and reusable for diagnosis; it is not a new hidden final test.

Score exact final answers and both-correct pairs separately for every group.
Hybrid additionally reports exact extracted events, malformed outputs and entire
state trajectories. Invalid extraction fails the affected story, with no oracle
repair or gold-event fallback. All primary inference sees only schema/text;
simulator state is used only for labels/scoring. A canonical-event oracle is
reported separately as a tracker ceiling diagnostic, never as hybrid performance.

Reliability gate: >=95% final accuracy and >=90% pairs in EVERY group, both seeds.
A useful curation improvement: >=5 percentage points pooled final accuracy over
original-data arm on the same suite, in BOTH seeds. Hybrid improvement uses the
same threshold against curated direct. These small correlated template suites
support only scoped conclusions; no significance or universal guarantee claimed.

## Separate 20M track

Prepare a bounded TinyStories source-train slice, plus generated arithmetic and
passage-grounded tracking questions. Preserve source revision/card/license and
raw slice; exact and token-shingle deduplication before group splitting. Validate
procedural answers with independent checks; story filtering is not factual or
comprehensive editorial validation. Record actual token mix, not just row counts.
This turn prepares the candidate corpus and evaluation design; no 20M training
is included in this six-run specialist comparison. Keep mixed-v2 intact. Before a
20M comparison, fix a common evaluation stream and equal token budget; do not
compare loss/BPB across different streams. Code/explanation additions can follow
when their validators are ready, not as unchecked filler.

## Completed results

All six full runs completed 2,000 updates; no cap truncation. Three 20-update
pipeline checks completed first. User prediction was that better data alone
would suffice: improvement is supported, reliability at this budget is not.

| Arm | Seed | Train answer | Dev answer | Dev both-correct pairs | Train seconds | Target tokens |
|---|---:|---:|---:|---:|---:|---:|
| original | 42 | 75.0% | 45.0% | 5.0% | 80.5 | 96,005 |
| curated | 42 | 100.0% | 91.2% | 83.3% | 96.9 | 96,239 |
| hybrid | 42 | 100.0% | 60.0% | 60.0% | 69.8 | 186,261 |
| original | 43 | 77.7% | 39.6% | 5.0% | 83.7 | 96,002 |
| curated | 43 | 69.8% | 55.0% | 19.2% | 100.6 | 96,237 |
| hybrid | 43 | 100.0% | 79.6% | 61.7% | 69.4 | 186,135 |

Curation gains: +46.25 and +15.42 percentage points in seeds 42/43. Both exceed
the predeclared five-point gate. Hybrid versus curated gains: -31.25 and +24.58
points, so no consistent hybrid improvement. No arm passes every reliability
gate in both seeds. These are fresh same-update comparisons, not performance
ceilings or equal-compute comparisons. The original-data models are only
75.0%/77.7% accurate on their own training stories at this budget.

Both hybrid seeds have 100% final answers, pairs, extracted events and whole-state
trajectories in familiar/order/long groups. On held-out wording, seed 42 has
0% final accuracy in wording/both groups (all 96 stories rejected at an invalid
extraction); seed 43 gets 52.1%/45.8% answers but only 8.3%/0% pairs.
Gold-event tracker diagnostics are 100% on all 240 cases; this is NOT primary
hybrid performance. For example seed 42 maps "Leo enters the hall" to
`pick_up Leo hall`, and the typed interface rejects it without repair.

Curated-direct seed 42 fits training perfectly, but seed 43 reaches only 69.8%.
This means the seed gap cannot be attributed solely to unseen-story transfer;
optimization/training duration remains unresolved. Do not conclude data alone
can never work, or that an internal MoE is needed.

Maximum sampled MPS driver allocation across full runs was 4.084 GB (decimal);
all ended with zero live tensor bytes. These phase samples are not continuous
peaks or a guarantee for larger models. Frozen tracker parent hash unchanged.

105 tests pass. Reporter checks source/data/output hashes, dataset reproduction,
simulator labels, all saved scores, Adam counters, and full hybrid replay using
own predicted states. Each runner reload-checks four GPT examples; the reporter
does not rerun all GPT generations. Original final test unopened.

[Full verified results and run IDs](records/curated-tracking-result.json).
[Dataset manifest](records/curated-tracking-manifest.json).
[Separate 20M candidate](SMALL_LANGUAGE_CURRICULUM.md).

The bounded longer-training comparison is now completed through a separate
faithful continuation adapter. See [continuation results](CURATED_CONTINUATION.md)
and [current next task](RESUME.md). The original fresh-run runner and all parent
snapshots remain unchanged.
