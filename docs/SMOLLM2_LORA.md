# SmolLM2 LoRA tracking pilot

## Frozen protocol — September 25, 2026

User authorizes a memory smoke then one bounded training pilot if it fits.
Hypothesis: supervised adapter updates improve state answers beyond output-format
learning while preserving short story behavior. No hyperparameter sweep or retries
on numerical/resource failure. The original specialist final test stays unopened.

Data:64 training stories (32 pairs),128 single-field questions;16 held-out stories
(8 pairs),32 questions. Four event structures: drop order, recipient, object
identity, return with/without pickup. Half held-out pairs use shared entity vocabulary
in new combinations; half use entirely new entity vocabulary. Structures/wording
are shared, so this is not an unseen-language or unseen-structure generalization test.
Seeds6101/8101/9101; every story independently replayed by the prior grammar checker;
all80 strings distinct and disjoint from the previous16 diagnostic stories. No test
label is passed to training. Eight older broad-story prompts measure retention.

Pinned SmolLM2 parent, torch2.6.0/transformers4.49.0/accelerate1.4.0/peft0.14.0.
FP16 frozen parent; FP32 LoRA weights; no quantization. Rank8,alpha16,dropout.05,
q_proj/v_proj in all24 layers. Gradient checkpointing, batch1, accumulation2,
AdamW lr0.0002,weight_decay0,clip1,80 optimizer steps,seed42. Target-token-only
cross entropy including EOS; prompt tokens masked. No thinking traces or RL.
No sequence truncation: assert <=256 tokens. Training examples shuffled each epoch.

Smoke: two updates on the longest training example (discard adapters afterwards).
Require finite loss/gradients, changed adapter weights, unchanged base fingerprint,
MPS driver <=8GiB, process peakRSS<=10GiB, swap growth<=512MiB, <=5minutes.
Pilot starts from fresh seeded adapters, not the smoke weights. Same resource caps,
30minute whole-run cap. Stop on failure; do not quietly alter precision/budget.
One worker at a time. Phase-boundary cache release; no allocator-limit overrides.

Parent and adapter controls use identical native chat prompts, MPS FP16, greedy
24 new tokens for questions and96 for stories. Evaluation in eval/inference mode.
Exact answer: case-insensitive exterior whitespace/final punctuation normalization.
Semantic answer: exactly one distinct candidate entity mentioned, which must equal
label; `no one`/`no-one` equivalent to nobody. This conservative parser is frozen
before pilot output. Reject explicitly negated or conditional answers conservatively. Report format-valid rate separately. Both fields needed for complete
story; all four answers for a paired success. Report location/holder and entity groups.
Provisional gain: >=8/32 more semantically correct answers, >=24/32 total, and
>=4/8 fully correct pairs. No significance or universal reliability claim.

Retention: one unblinded reviewer scores grammar/coherence/premise0–2 using previous
rubric on newly generated parent and adapter outputs, without changing older ratings.
Pass if full C+P count drops by no more than1/8 and no rubric mean drops >.25.
A training accuracy rise alone is not a success. No automatic promotion of adapters.

Save source/protocol/data snapshots, hashes, runtime, losses, memory, full outputs,
base before/after fingerprints and changed adapter fingerprints. Verify serialized
adapter tensors against in-memory tensors. Keep parent and completed runs intact.
Adapters/weights under ignored runs are local and need backup.

## Completed pilot

Run `smollm2-lora-pilot-20260926T003455Z-029381`. Smoke completed separately in10.23seconds; pilot completed in
188.08seconds including baseline, training and evaluations.80 optimizer updates,
batch1/accumulation2:160 training-question presentations from128 examples. No RL,
thinking targets, full fine-tuning, quantization or automatic sweep.

**1,572,864 adapter parameters changed; all1,711,376,384 original parameters remained
identical by fingerprint.** Adapters are about0.092% of the parent parameter count.
The smoke adapters were preserved as evidence but not used to initialize the pilot.

| Same held-out questions | Unchanged parent | Trained adapter |
| --- | --- | --- |
| Exact answers |14/32|28/32|
| Semantically correct answers |19/32|28/32|
| Format-valid answers |24/32|31/32|
| Location answers |11/16|15/16|
| Holder answers |8/16|13/16|
| Both fields correct per story |5/16|12/16|
| Both stories completely correct per pair |1/8|5/8|
| Shared entity vocabulary, new combinations |9/16|15/16|
| Unseen entity vocabulary |10/16|13/16|

Predeclared gain gate passes: nine additional semantic answers,28>=24 total,
and5>=4 complete pairs. This is improvement beyond formatting under the frozen
parser. It is not a comparison against the previous0/16 two-field diagnostic,
which used different questions and cases. Conservative semantic scoring rejects
multiple candidates and explicit negation/conditionals; all outputs are archived.

Four remaining errors: one room rendered `basin` instead of `basement`; three holder
errors on return-trip cases, including failure to distinguish pickup from leaving
an object. The first16 training questions score14/16; this is a fixed small training
probe, not full training accuracy. Last minibatch loss0.0059 is not an accuracy metric.

## Broad-story retention

Eight newly generated parent outputs exactly match the prior saved reference; the
same ratings were checked and retained. One unblinded reviewer rated adapter outputs.
Parent vs adapter: grammar2.0→2.0, coherence1.625→1.625, premise1.5→1.875;
full coherence+premise **5/8→6/8**. Fixed retention gate passes. The rainbow story now
keeps its goal; the injured-bird problem and umbrella-promise repetition remain.
No measured decline on this small check, not proof of general-language preservation.
No continuation-specific tracking improvement was established by this answer-only
training pilot. Four familiar structures and one seed limit generalization claims.

## Resource fit and verified checkpoint

Sampled peak driver **4.989GiB**; process peakRSS **3.548GiB** (overlap; do not add).
System swap2386.31→2378.31MiB, no growth. All resource/finite-gradient checks pass.
Gradient checkpointing, short sequences(max134 tokens) and frozen parent make this
specific pilot manageable; this does not establish full fine-tuning feasibility.

Serialized adapter tensors exactly match memory. Adapter weights occupy6,304,096bytes
(about6.3MB), excluding config and parent. A fresh process loaded the adapter from
disk and exactly reproduced the first held-out answer (`office`); this is a one-case
reload smoke, not replay of every output. Original weight file hashes and dependency
lock unchanged. No model default replacement, commits or pushes. No active jobs.

Checkpoint: `runs/smollm2-lora-pilot-20260926T003455Z-029381/adapter/` (ignored, local; needs backup).
[All parent/adapter outputs](SMOLLM2_LORA_SAMPLES.md),
[decision](records/smollm2-lora-decision.json),
[run metadata](records/smollm2-lora-pilot.json),
[smoke](records/smollm2-lora-smoke.json),
[full portable outputs](records/smollm2-lora-outputs.json),
[retention ratings](records/smollm2-lora-retention-review.json),
[reload verification](records/smollm2-lora-reload.json),
[frozen data](records/smollm2-lora-data.json).

## Next recommendation

Keep this adapter as a candidate and preserve the parent. Confirm the same fixed
80-update recipe with a second training seed before increasing training time or
changing data. Report variation without selecting only the best seed; retain the
same diagnostic/retention checks and add a fresh test set before future model
selection. No second run or additional training is queued. The next experiment
must explicitly parameterize seed rather than silently editing a completed run.

LoRA implementation follows [PEFT0.14 documentation](https://huggingface.co/docs/peft/v0.14.0/tutorial/peft_model_config).

## Frozen second-seed confirmation — September 25, 2026

User authorized one confirmation run. Use seed43 for adapter initialization,
dropout and training order, versus original42. Same64 training stories,128 questions,
16 evaluation stories/32 questions,8 retention prompts,80 updates and hyperparameters.
Re-use passed memory smoke because the training path/resource budget is unchanged.
Fresh adapters from the original parent, not a continuation of seed42. No data rebuild.
Only seed parametrization and distinct artifact naming change in runner.

Reproduce the unchanged parent outputs and verify they match seed42's parent. Apply
the same frozen scoring and thresholds to seed43. Confirmation requires both seeds
pass tracking (+8 semantic answers,>=24/32,>=4/8 pairs) and retention gates. Report
both outcomes, shared versus changed errors; never choose only the better result.
A same-data second seed measures training variability, not a fresh independent test.
Keep earlier scripts/records/run snapshots where practical; do not overwrite first
results. No additional seeds or training-length sweep. Same8GiB driver/10GiB RSS/
512MiB swap-growth/30minute limits. Single unblinded retention review remains a
limitation. Fresh-process reload checks one output after saving the new adapter.

## Second-seed result

Seed43 run `smollm2-lora-seed43-pilot-20260926T005602Z-b74034` completed in177.85seconds including evaluation.
**Answer-level gains repeat, but full predeclared confirmation FAILS** because
seed43 solves3/8 complete pairs, below4/8. Keep thresholds unchanged.

| Metric | Parent | Seed42 | Seed43 |
| --- | --- | --- | --- |
| Semantic answers |19/32|28/32|27/32|
| Exact answers |14/32|28/32|27/32|
| Format valid |24/32|31/32|31/32|
| Location correct |11/16|15/16|15/16|
| Holder correct |8/16|13/16|12/16|
| Complete stories |5/16|12/16|11/16|
| Complete counterfactual pairs |1/8|5/8|3/8|
| Shared vocabulary/new combinations |9/16|15/16|14/16|
| Unseen entity vocabulary |10/16|13/16|13/16|
| Broad-story full coherence+premise |5/8|6/8|6/8|
| Tracking gain gate |control|PASS|FAIL|
| Retention gate |control|PASS|PASS|

Seed43 clears the semantic-gain and absolute-answer thresholds (+8,27/32), but
misses the pair threshold. Its five answer errors affect five different pairs,
whereas seed42's four errors affect three pairs; the pair-score difference is not
proof of a large capability gap. Both runs improve over the identical parent,
but neither establishes reliable tracking on arbitrary stories.

Both seeds say `basin` for `basement` and mistakenly assign the left-behind object
to Jules in one return-trip case. Seed43 fixes seed42's two missed pickups but
introduces three holder errors after dropping/leaving objects. All four seed43
holder errors say a person carries an object whose true holder is nobody. This
supports targeted work on keeping dropped objects separate from person movement,
not claiming that more training time alone is known to fix the problem.

Retention remains a small, single-reviewer, unblinded check. Seed43 grammar2.0,
coherence1.875,premise1.875; parent2.0/1.625/1.5. The injured bird now seeks a safe
crossing rather than flying without addressing injury; umbrella output still
repeats the setup, and rainbow goal is underdeveloped. Seed42 and43 both score6/8
full C+P but succeed on different stories. These are the same eight retention
prompts, not new independent evidence about all language ability.

## Verification and artifacts

All32 parent answers and8 parent continuations reproduce seed42 controls exactly.
Data hash, runtime versions, parent revision and scoring implementation match.
Training-code differences are limited to seed control, metadata and separate
artifact names with overwrite protection. Old record/scorer hashes remain intact.
All1,711,376,384 parent parameters unchanged;1,572,864 adapter parameters changed.
Serialized tensors match in-memory weights; fresh-process reload reproduces one
held-out answer. Six scorer tests pass. No original specialist final test opened.

Peak sampled driver4.979GiB; peak processRSS3.076GiB (overlap; do not add), system
swap unchanged. Both runs use80 updates, no automatic extra training or model
promotion. New6.3MB adapter is in `runs/smollm2-lora-seed43-pilot-20260926T005602Z-b74034/adapter/`, ignored/local.
Parent, seed42 and seed43 all preserved. No commits/pushes or dependency-lock changes.

[Seed43 decision](records/smollm2-lora-seed43-decision.json),
[all outputs](SMOLLM2_LORA_SEED43_SAMPLES.md),
[run metadata](records/smollm2-lora-seed43-pilot.json),
[portable outputs](records/smollm2-lora-seed43-outputs.json),
[retention review](records/smollm2-lora-seed43-retention-review.json),
[reload check](records/smollm2-lora-seed43-reload.json).

## Next recommendation after confirmation

Keep both candidates and the parent. Next bounded change: a balanced training-data
revision with more varied drop/leave/pickup contrasts, mixed with the existing
successful examples. Freeze fresh held-out combinations before training; keep both
current adapters as controls and retain broad-story checks. Hold update budget
fixed to distinguish data effects from extra training. Do not hand-copy these failed
evaluation sentences into training. No third seed, longer run or data revision has
been started; existing two-seed evidence is a mixed confirmation, not a failed run.
