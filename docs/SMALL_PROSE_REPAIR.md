# Bounded short-prose repair

Frozen before training/evaluation, September 26, 2026.

Hypothesis: coherent short continuation targets can repair prose quality while retaining useful instruction and tracking gains. One exploratory seed; no promise of general reasoning. Continue the saved 1200-update 360M FP32 LoRA checkpoint for exactly 400 updates, with fresh AdamW, learning rate 0.00005, 20-update warmup and cosine decay to 10%, two microexamples per update, seed 42. Fixed 256-token right padding with loss masking only, as verified by the earlier FP32 diagnostic. Save 200/400; evaluate the fixed 400 endpoint, not development-loss selection.

The 40/40/20 story/tracking/instruction example mix remains. Replace 1024 natural continuations with 32 Codex-authored, reviewed plot templates, each with 32 distinct-name variants; these are NOT 1024 independent plots. Retain 256 checked state summaries, original 1024 tracking and 512 instruction examples. Targets explicitly advance goals while preserving objects. Review is not an independent semantic oracle. Frozen new checks have no exact prompt overlap with training or previous evaluation. Development loss remains a diagnostic only.

Run a four-update numerical smoke first. Hard sampled resource limits: 4 GiB Metal driver memory, 6 GiB process peak RSS, 128 MiB system swap growth, five minutes smoke / fifteen minutes training. On numerical/resource failure stop, no raised limits or retries. Sampling cannot guarantee instantaneous memory peaks. Previous runs and weights are preserved.

Fresh frozen greedy evaluation compares the starting adapter with repair on 128 tracking, 32 instruction, 32 interleaved-composition answers and 16 prose prompts. Original parent is an additional prose-only reference. Same token limits (96 prose, 48 instruction, 24 tracking), native chat and FP32. No test-time weight changes. Evaluation limits same memory caps, ten minutes.

Before reading outputs, freeze success gates: repair full coherence+premise scores improve by at least 4/16 over starting adapter and reach at least the parent count; each mean grammar/coherence/premise score does not decrease from starting adapter; tracking loses at most 4/128 and instructions at most 2/32. Composition reported separately. Absolute useful-prose threshold is 12/16 full coherence+premise. Single unblinded Codex 0/1/2 rubric: 2 clean, 1 minor defect, 0 major defect. No independent/human-review claim. If relative gates fail, do not promote or automatically extend training.

## Result: completed, prose gate failed; stop this training branch

Training `small-prose-repair-pilot-20260927T024652Z` completed400 updates in 7.33 minutes.
Fixed400 endpoint, cumulative1600 updates from pretrained parent, fresh optimizer.
FP32 base unchanged, adapter changed; starting/serialized adapter hashes verified.
Peak sampled driver2.735GiB, RSS1.154GiB, zero swap growth. All limits passed.
Training presented320 story,320 tracking,160 instruction examples;11609 supervised tokens.
The1024 variants are a pool, not all seen. Library versions preserved in run metadata:
Torch2.6.0,Transformers4.49.0,PEFT0.14.0; Accelerate1.15.0 versus prior run1.4.0.
Both current controls and repair were evaluated in the same environment. No matched
unchanged-data continuation control, so gains cannot be attributed solely to new targets.

Fresh evaluation `small-prose-repair-eval-20260927T025420Z` produced432 outputs in 4.43 minutes.
Weights unchanged during inference. Original parent received only16 prose prompts;
starting/repair each received208 prompts. All outputs/hash checks verified.

| Fresh check | Starting adapter | Repair400 |
|---|---:|---:|
| Tracking answers |61/128|70/128|
| Complete tracking worlds |1/32|2/32|
| Instructions |23/32|25/32|
| Interleaved composition |15/32|16/32|
| Complete composition worlds |0/8|0/8|
| Full coherence + premise |3/16|4/16|
| Grammar mean /2 |1.750|2.000|
| Coherence mean /2 |0.625|1.0625|
| Premise mean /2 |1.0625|1.250|

Original parent full prose1/16 on these fresh prompts. Scores from a single unblinded
Codex review of all48 stories, not human or independent review. Repetition often fell,
and fish-feeding/spare-thread continuations worked. Gate/bowl, ladder sequence,
missing-bowl and oversized-drawing problems remain. One seed and small subjective
sample do not establish broad generalization or statistical reliability.

Retention gates passed, but required prose gain of4/16 failed (observed+1), as did
absolute12/16 threshold. Preserve repair as an experimental narrow-task candidate;
do not promote as a generally improved story model or replace the current default.
No further runs queued. Memory permits this scale; unsuccessful prose repair does
not prove that useful improvement is impossible on this hardware. This evidence
supports stopping this recipe, not purchasing hardware or automatically scaling/RL.

Evidence: [decision](records/small-prose-repair-decision.json),
[training](records/small-prose-repair-pilot.json),
[evaluation](records/small-prose-repair-evaluation.json),
[review](records/small-prose-repair-story-review.json),
[samples](SMALL_PROSE_REPAIR_SAMPLES.md), [targets](SMALL_PROSE_REPAIR_TARGETS.md).
Ten existing scoring tests passed. No commits/pushes; original specialist final test unopened.
