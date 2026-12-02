# SmolLM2 balanced drop/pickup mix

## Frozen protocol — September 25, 2026

User authorizes revised data at fixed80-update budget, retaining successful cases
and freezing fresh evaluation before training. Two matched seeds42/43, sequential,
no sweep. Hypothesis: varied drop/leave/pickup examples reduce false carriers while
preserving existing tracking and broader stories.

Training remains64 stories/128 single-field questions:32 original stories (first16
balanced pairs, all four original structures) plus32 new stories (16 pairs across
own return, recipient return, another person retrieving, and two-object re-drop).
Same training vocabulary; half holder targets nobody, half named carrier.
Fresh evaluation32 stories/64 questions:16 original-structure stories plus16 targeted
stories; each half splits equally between shared vocabulary and unseen vocabulary.
Same grammar/templates within families, new combinations, not unfamiliar language.
Independent grammar replay validates every label/legal action. No exact story overlap
between fresh evaluation and either training corpus or historical diagnostics.

Same pinned parent, rank8 q/v LoRA,alpha16,dropout.05,FP16 base/FP32 adapters,
AdamW lr.0002,clip1,batch1,accumulation2,target-only loss,80 updates per seed.
From fresh parent adapters, not continuing old candidates. Training dataset size and
presentations(160) fixed, but longer examples may increase token exposure/compute;
record token lengths, do not call this token-budget-matched. No model architecture,
precision, optimizer or prompt change. Same finite-gradient and8GiB driver/10GiB
RSS/512MiB swap-growth limits,30minute cap per run. Two-step longest-example smoke
on revised data before training; discarded as initialization.

For each seed, evaluate matched saved old adapter on fresh64 questions and8 broad
stories, restore initial new-adapter tensors exactly, then train and evaluate revised
adapter. Parent also evaluated; original8-story prompts unchanged. All old-adapter
loads/state restores are hash checked. Single model in memory; no adapter merging.
No test labels used in training, no failed diagnostic sentences copied into targets.

Use unchanged exact/semantic scorer from first pilot. Report location/holder,
complete pairs, original versus targeted structures and entity vocabulary separately.
Predeclared per-seed success: revised targeted semantic accuracy >= old+4/32;
targeted complete pairs >= old+2/8; original-structure semantic answers no more than
2/32 below old; original complete pairs no more than1/8 below old. Broad retention:
relative to matched old adapter, full C+P drop <=1/8 and rubric means drop <=.25.
Both seeds must pass to call the new mix confirmed. Report all results even if one
seed fails; do not alter data or budget between seeds.

One unblinded reviewer, same0–2 grammar/coherence/premise rubric. Fresh evaluation
becomes development evidence after use; do not tune on its exact strings. Original
specialist final test remains unopened. Save frozen data/protocol/source, outputs,
resource records, base/adapter fingerprints and usable adapters. Keep old checkpoints,
records and scorer intact. No commits/pushes or automatic model promotion.

## Completed result: revised mix not confirmed

Both80-update runs completed, but neither passes the predeclared targeted-gain
criteria. **This data revision did not produce a reliable improvement.** Seed42
regresses; seed43 improves slightly, without better complete-pair performance.
Do not choose only the favorable seed or replace the original candidates.

| Same fresh cases | Old42 | Revised42 | Old43 | Revised43 |
| --- | --- | --- | --- | --- |
| Targeted semantic answers |22/32|20/32|24/32|25/32|
| Targeted complete pairs |1/8|0/8|2/8|2/8|
| Original-pattern semantic answers |27/32|22/32|27/32|28/32|
| Original-pattern complete pairs |4/8|2/8|4/8|4/8|
| All semantic answers |49/64|42/64|51/64|53/64|
| All complete pairs |5/16|2/16|6/16|6/16|
| Broad-story full coherence+premise |6/8|6/8|6/8|6/8|

Unchanged parent:27/64 answers,1/16 complete pairs. These are fresh cases, so do not
compare their totals directly with earlier32-question scores. The original LoRA
adapters remain substantially ahead of the parent on this set. Replacing half the
training stories is not established as a better recipe. Both revised adapters still
outperform the parent, but that does not satisfy the old-adapter comparison.

Seed42 targeted holder accuracy stays10/16 while targeted location declines12→10/16;
original-pattern holder accuracy declines14→10/16. Seed43 targeted holder rises11→12/16
and original holder12→15/16, while original location falls15→13/16. This is mixed
state-tracking behavior, not merely cleaner formatting. No architecture-only or
broad language-generalization claim is justified.

Both retention gates pass, using one unblinded reviewer and the same8 prompts.
Revised42 G2/C1.875/P1.875; revised43 G2/C1.75/P2. Original matched values are
2/1.625/1.875 and2/1.875/1.875. Full C+P stays6/8, though successful stories differ.
Revised43's injured bird eventually receives treatment but flies to help before
healing; this is rated weak transition(C1), unlike complete omission of injury.
Promise-only umbrella repetition remains. These limited results do not prove
preservation of all language capabilities.

## Resource and integrity checks

Seed42 run `smollm2-lora-mix-seed42-pilot-20260926T011538Z-54cbf7`,253.52seconds;
seed43 `smollm2-lora-mix-seed43-pilot-20260926T012016Z-8ea65a`,253.69seconds.
Peak sampled driver5.195/5.187GiB, processRSS3.611/3.704GiB(overlap; do not add).
System swap growth0/-8MiB. Smoke passed. No Metal or numerical error.

Both runs change1,572,864 adapters while1,711,376,384 parent parameters remain
identical. Old adapter controls loaded by verified hash; fresh initialization restored
exactly before training. Parent outputs match across runs; old retention outputs
match saved controls. All old record/data/scorer hashes intact. Saved tensors match
memory, and each revised adapter reload reproduces one held-out answer in a fresh
process. Six scorer tests pass. Original specialist final test remains unopened.

Token audit: old seed42/43 input exposures17,050/17,087, revised18,031/18,092
(+5.75%/+5.88%); target tokens433/430→427/427. Maximum sequence134→137.
Update count, examples presented and dataset size match; exact token exposure does
not. Data size is64 training stories/128 questions in both recipes. This compares
replacement mixture/content at a fixed update budget, not a pure token-matched trial.

[Combined decision](records/smollm2-lora-mix-comparison.json),
[seed42 decision](records/smollm2-lora-mix-seed42-decision.json),
[seed43 decision](records/smollm2-lora-mix-seed43-decision.json),
[seed42 samples](SMOLLM2_LORA_MIX_SEED42_SAMPLES.md),
[seed43 samples](SMOLLM2_LORA_MIX_SEED43_SAMPLES.md),
[frozen data](records/smollm2-lora-mix-data.json),
[token audit](records/smollm2-lora-mix-token-audit.json).
Adapters are in each run's `adapter/` directory, ignored/local and not Git-backed.
No active jobs, default replacement, commits/pushes or dependency-lock changes.

## Next recommendation

Retain original adapters as current candidates and preserve revised ones as evidence.
Before another data change or longer run, measure accuracy/loss on the new training
contrasts versus held-out contrasts, separately for location/holder and event family.
The saved first16 training-question probe covers retained examples only; seed42's
14/16 there does not establish that it learned the new contrasts. This missing
measurement prevents distinguishing inadequate fit from generalization/interference.
Do not assume the revised data is universally bad or that extra updates will fix it.
No additional diagnostic, training or dataset revision has been launched.
