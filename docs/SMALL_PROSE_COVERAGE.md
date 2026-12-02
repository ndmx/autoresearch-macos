# Broader continuation coverage: one longer run

Frozen protocol, September26,2026. User explicitly requested improvements and a longer meaningful run after the prior repair failed its prose gate.

Hypothesis: the last run provided too little diverse, correct continuation practice to reliably change story behavior. It presented320 story examples from a1280-row pool; only32 narrative templates existed. This exploratory recipe doubles reviewed plots to64, reduces renamings to12 per plot (768 narrative rows), retains256 simulator-checked summaries, and guarantees every row in every training pool is presented. This tests the combined broader-data/greater-exposure recipe, not an isolated causal effect of either. Name variants are not independent plots. Earlier failures informed design; new tests withhold exact prompts/entities, not all underlying problem families. No test answers enter training.

Continue the latest400-update repair adapter, retaining its narrow task gains. Frozen SmolLM2-360M-Instruct parent;1,638,400 trainable LoRA q/v parameters,r16,alpha32,dropout0.05. FP32, fixed256 right padding with label mask only. Two microexamples per update. AdamW5e-5,100-update warmup, cosine decay to10%,clip1,seed42,fresh optimizer. 40/40/20 example mix: story/tracking/instruction. 2400 updates,4800 presentations:1920 story,1920 tracking,960 instruction. Pool sizes1024/1024/512; shuffled sampling without replacement guarantees full coverage before reuse. Record actual unique rows and template counts; assert complete coverage at end.

Six-update numerical smoke first. Train at most65minutes, expected40–50min; stop on error with no retry. Sampled caps:4GiB Metal driver,6GiB RSS,128MiB system swap growth. No precision changes, no larger model, no RL. Save600/1200/1800/2400 with optimizer/RNG state. Fixed2400 endpoint for final evaluation; development NLL at checkpoints is diagnostic, not selection. No cherry-picking a prior checkpoint using final tests. Previous artifacts/default remain unchanged. A single serial supervisor runs training then evaluation then scoring, never retries.

Compare starting repair adapter against endpoint on fresh128 tracking,32 exact instruction,32 interleaved composition and24 story prompts (432 outputs total). Native chat,FP32,greedy96/48/24 token limits; no test-time weight changes. Evaluate once after training with same resource caps and15-minute deadline. Final automated report must remain pending until a hash-bound review of all48 stories.

Frozen gates: full coherence+premise improves by at least6/24 AND reaches at least12/24; each grammar/coherence/premise mean does not decrease; tracking loses at most4/128 and instructions at most2/32. Report composition separately. Strong absolute prose threshold18/24. Review0=major defect,1=minor defect or incomplete goal advancement,2=clean. Repetition counts against coherence; unexplained state changes and unresolved explicit constraints against premise. Single unblinded Codex review, not human/independent. Passing is provisional, not proof of broad generalization; confirmation would be a separate run. No automatic further training after this pipeline.

Targets: [64 templates](SMALL_PROSE_COVERAGE_TARGETS.md). Runtime dependencies pinned to Torch2.6.0 from project lock,Transformers4.49.0,PEFT0.14.0,Accelerate1.15.0 (same as prior repair).

Launch verification: six-update smoke passed;10 scoring tests and3 supervisor tests passed. Failure prevents evaluation, duplicate launch is rejected, and successful automatic scoring remains awaiting story review. Launch audit is `docs/records/small-prose-coverage-launch-audit.json`.

## September27,2026: completed review; no confirmation run

Training completed2400 updates in37.68min, followed by3.71min evaluation. Every
training row was presented; four checkpoints and source/data/protocol hashes verified.
Base unchanged,adapter changed,inference weights unchanged. Peak sampled driver2.735GiB,
no swap growth. Review covers all48 stories, using the predeclared rubric.

| Fresh check | Starting repair400 | Coverage2400 |
|---|---:|---:|
| Tracking answers |69/128|115/128|
| Complete tracking worlds |1/32|22/32|
| Instructions |25/32|27/32|
| Interleaved composition |15/32|21/32|
| Complete composition worlds |0/8|0/8|
| Full coherence + premise |6/24|10/24|
| Grammar /2 |1.9583|2.0000|
| Coherence /2 |1.0000|1.0833|
| Premise /2 |0.8333|1.0833|

Prose improved by4, below required6, and10 full stories misses the12 minimum.
All retention/mean-quality gates pass, but overall and strong18/24 prose gates fail.
Examples: empty jug still supplies juice; one brush becomes brushes; kite location
contradicted. Correct continuations include explicit bracelet removal, separating a
cracked egg and finishing the three-star card. Legitimate new events and ordinary
implicit handling were allowed; each score includes a short public rationale.
Single unblinded Codex review, not independent or human; no statistical significance
or generalization claim. Results establish strong observed narrow tracking gains,
not reliable whole-story composition (still0/8 complete interleaved worlds).

User authorized a different-seed repeat conditional on prose and retention success.
Condition failed: no confirmation run launched. Preserve the2400 checkpoint as an
experimental tracking candidate, not a broadly promoted prose model. No change to
default adapter, no automatic further training, no commits/pushes.

Next proposed teaching change: paired continuation examples where one changed state
fact changes the valid next action (available vs exhausted quantity, moved vs unmoved
container, one vs two tools), with explicit prerequisites in targets. This is a
hypothesis, not a guarantee or a launched run. Use newly constructed families and
fresh evaluation; do not copy current test prompts/answers into training.

Evidence: [decision](records/small-prose-coverage-decision.json),
[48-story review](records/small-prose-coverage-story-review.json),
[all outputs](SMALL_PROSE_COVERAGE_SAMPLES.md),
[closeout audit](records/small-prose-coverage-closeout.json).
