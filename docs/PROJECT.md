# AutoResearch: project chronology

This is the maintained project record. The operating instructions are in [GUIDE.md](GUIDE.md); the [notebook](../analysis.ipynb) reads the supporting JSON records and actual saved runs. Dates below distinguish historical records from newly measured results.

## March 2026 — upstream foundation

The fork chain is [karpathy/autoresearch](https://github.com/karpathy/autoresearch) → [miolini/autoresearch-macos](https://github.com/miolini/autoresearch-macos) → [ndmx/autoresearch-macos](https://github.com/ndmx/autoresearch-macos).

The original design gives an AI coding agent a small training program, a fixed training budget, and a held-out evaluation score. The agent proposes changes, trains, evaluates, and keeps useful changes. This fork adds Apple Silicon/MPS execution and custom-corpus training. The current preparation code requires macOS with MPS available.

## March 12–17, 2026 — local experiments

Git preserves 305 scored records, with experiment identifiers reaching 379. These records include changes to architecture, optimizer settings, and learning-rate schedules. The checkout ends at `402d3336a8d3`, experiment 379. Not every experiment number is present, and commit presence does not establish whether a trial was kept or discarded.

The [recovered log](records/experiments.json) retains exact commit subjects, hashes, dates, explicit phase labels, and scores. Missing decisions, memory measurements, and durations remain unknown. [summary.json](records/summary.json) lists the gaps.

Experiment 376 (`1355b4a`) supplies the reference architecture: four layers, aspect ratio 85, 384-wide embeddings, three KV heads, weight decay 0.02, and warmdown ratio 0.50. Its recorded score is 0.679559. The [configuration extracted from Git](records/historical-baseline.json) preserves the evidence.

Earlier reports claimed a later three-hour score of 0.647081, but neither that trained checkpoint nor a matching scored commit was recovered. Reports also describe longer budgets than the 300-second constant stored in Git. Those claims are not new measurements or comparable acceptance targets.

## September 23, 2026 — inventory and consolidation

Source code and experiment history survived, but the original custom corpus, tokenizer cache, model checkpoints, and `results.tsv` were absent from the searched local locations and Git history. The dataset staging directory was empty.

Related material was brought into this repository. Duplicate setup documents and archived presentations have now been replaced by this chronology, the current guide, and one active notebook. The empty staging tree was removed. Dataset text and tokenizer artifacts have one home under `data/`; completed run snapshots remain under `runs/` as reproducibility evidence.

## September 23, 2026 — upstream reliability fixes

The review compared original upstream `228791fb499afffb54b46200aca536f79142f117` and Mac upstream `537c6e6d0ecf7d28f9d70ce20bb05d8c7ed9cfce`. Selective changes preserved the local model and Mac adaptations:

- [NaN loss detection](https://github.com/karpathy/autoresearch/commit/0be1e4fdf988) stops invalid training runs.
- [Missing training-shard detection](https://github.com/karpathy/autoresearch/commit/c2450add72cc) prevents an empty infinite loop; this port uses an explicit exception.
- [Notebook bounds correction](https://github.com/karpathy/autoresearch/commit/f32ab047a298) was applied to the former notebook. The current notebook now reads run manifests and does not depend on that old chart code or a missing TSV.

Local preparation also fails before downloading when a configured corpus is missing, validates empty splits, and prepares a custom tokenizer without requiring an unrelated parquet cache.

## September 23, 2026 — reproducible corpus reconstruction

The exact old dataset revisions and mixture could not be recovered. A new sampled corpus was therefore defined in [corpus-recipe.json](records/corpus-recipe.json), using pinned revisions and explicit extraction fields:

| Source | Selected documents before deduplication |
| --- | ---: |
| nampdn-ai/tiny-codes | 10,000 |
| nampdn-ai/tiny-math-textbooks | 5,000 |
| bigcode/the-stack-smol, Python | 2,000 |
| HuggingFaceTB/smoltalk | 3,000 |
| microsoft/orca-math-word-problems-200k | 3,000 |
| openai/gsm8k, main train | 7,473 |
| EleutherAI/hendrycks_math, algebra train | 1,744 |

The Bible component was omitted because the earlier accounts disagree about the translations. Namespace choices for generically named historical sources are reconstruction choices, not proof of the original recipe.

Exact-document deduplication leaves 32,213 documents. A seeded hash ordering assigns 30,602 whole documents to training and 1,611 to validation, totaling 92,156,408 UTF-8 bytes. No selected document straddles the split; semantic near-duplicate removal is not claimed. The corpus does not incorporate these sources' benchmark test splits.

An independent rebuild matched both text files, both split-membership lists, and the [manifest](records/corpus-manifest.json) byte-for-byte. An 8,192-token tokenizer was trained on the training text and passed its round-trip check.

## September 23, 2026, 17:58 UTC — short validation

A fresh 19,661,000-parameter model completed 120 optimizer steps in a 60-second measured budget. Evaluation over 16,384 tokens gave BPB 2.367124. The saved checkpoint reloaded strictly and produced finite forward-pass loss. See [validation-run.json](records/validation-run.json).

## September 23, 2026, 18:00 UTC — five-minute baseline

A second fresh model completed 562 optimizer steps and processed 4,603,904 training tokens. Measured training took 300.1 seconds; reported total runtime was 309.2 seconds. Evaluation over 65,536 tokens gave **BPB 1.5050501684**. Checkpoint reload and forward-pass checks passed. See [baseline-run.json](records/baseline-run.json).

These two scores have different training and evaluation budgets. They are not a controlled comparison with each other, or with the historical 0.647081 claim.

## September 23, 2026, 23:41–23:46 UTC — unified configuration and run control

`experiment.json` now defines model/optimizer parameters, seed, corpus, budgets, and progress/checkpoint intervals. The default keeps the four-layer reference model, seed 42, a 300-second training budget, and 65,536 evaluation tokens. The runner validates settings and saves the effective configuration beside immutable source snapshots.

Runs stream console output and write structured progress and exact final metrics. Atomic recovery checkpoints preserve model/optimizer state, random state, progress, and optional EMA weights. Ctrl-C stops at an optimizer-step boundary; explicit resume checks source, configuration, data, tokenizer, and environment before restoring progress and replaying the data position. MPS memory readings replace the old H100 utilization estimate; sampled tensor peaks are explicitly labeled.

Verification: 23 regression tests passed. A fresh 10-second MPS run completed 30 steps. A separate 20-second run was interrupted, restored at step 3, and completed 52 steps. Its final checkpoint reloaded strictly and produced finite forward-pass loss. These are functional checks, not evidence of improved model quality. Optional EMA recovery has not received a live integration check. See [run-control-verification.json](records/run-control-verification.json).

The notebook now separates seeds and runner protocols and excludes resumed runs from performance comparisons. Its four code cells were re-executed against all four saved runs. Establish a fresh five-minute baseline under this protocol before testing one optimizer change at a time; use paired seeds when later repeating candidate comparisons.

## September 23, 2026, 23:50 UTC — first configured five-minute baseline

Run `experiment-20260923T235002Z-3c63ae` completed from scratch with the saved default configuration (seed 42, runner schema 2). It processed 4,767,744 tokens across 582 optimizer steps in 300.48 measured training seconds. Total reported process time was 310.42 seconds. Evaluation over 65,536 tokens produced **BPB 1.4895322783**.

The saved checkpoint checksum matched its run metadata, strict reload passed, and a forward pass produced finite loss. Periodic recovery checkpoints were written throughout training. The sampled MPS tensor peak was 189,106,688 bytes; driver allocation at the end was 5,689,950,208 bytes. These are separate allocator readings, not additive measurements of total memory.

This establishes the baseline for the new runner. The earlier five-minute score was 1.50505 under the previous runner; that difference alone is not a controlled improvement claim. See [configured-baseline-run.json](records/configured-baseline-run.json). The notebook was refreshed against all five saved runs.

## September 23–24, 2026, 23:58–00:14 UTC — first controlled candidate batch

Three fresh runs executed sequentially using seed 42, 300-second budgets, and 65,536 evaluation tokens. Source, corpus, tokenizer, package, platform, and preparation hashes/settings matched the preceding configured baseline. Each candidate changed exactly one training setting.

| Experiment | Validation BPB (lower is better) | Steps | Training tokens |
| --- | ---: | ---: | ---: |
| Prior configured baseline | 1.489532 | 582 | 4,767,744 |
| Baseline repeat | 1.495198 | 574 | 4,702,208 |
| Matrix learning rate 0.020 (from 0.025) | **1.473081** | 572 | 4,685,824 |
| Warmdown ratio 0.65 (from 0.50) | 1.508532 | 574 | 4,702,208 |

The two baseline observations differed by 0.005665 BPB. Lowering the matrix learning rate improved BPB by 1.48% against the repeat and beat the prior baseline despite processing fewer training steps. Earlier decay performed worse than both baselines. These are single-seed candidate results; the two baseline observations do not establish a reliable noise distribution or statistical significance.

Decision: retain the default configuration for now, carry `MATRIX_LR=0.020` forward for paired-seed confirmation, and do not promote `WARMDOWN_RATIO=0.65`. Candidate configurations and the batch manifest are in `experiments/20260923T235844Z-first-candidates/`. All three checkpoint checksums matched; strict reload and finite forward-pass checks passed. See [first-candidate-comparison.json](records/first-candidate-comparison.json). The notebook was refreshed against all eight saved runs.

## September 24, 2026, 00:20–00:41 UTC — paired-seed confirmation

Four fresh five-minute runs compared matrix learning rates 0.025 and 0.020 on seeds 43 and 44. Candidate/baseline order was reversed between seeds. The seed 42 pair from the first candidate batch is included as exploratory evidence; it was used to select the candidate and is not independent confirmation. The batch recorded the promotion rule before execution: both new seeds must improve.

| Seed | Baseline BPB | Candidate BPB | Candidate improvement | Steps baseline / candidate |
| --- | ---: | ---: | ---: | ---: |
| 42 (exploratory) | 1.495198 | 1.473081 | +1.48% | 574 / 572 |
| 43 (confirmation) | 1.482849 | 1.534013 | -3.45% | 573 / 573 |
| 44 (confirmation) | 1.467521 | 1.460652 | +0.47% | 575 / 582 |

Across all three pairs, mean baseline BPB was 1.481856 and mean candidate BPB was 1.489249; the candidate was 0.50% worse by the ratio of those means. It improved two seeds but regressed more strongly on seed 43. Seed 44 also completed seven additional steps with the candidate as throughput rose late in the run, so its small gain cannot be attributed solely to learning rate.

Decision: **retain `MATRIX_LR=0.025`**. The lower rate failed the predeclared confirmation rule. All four new runs matched source/data/environment provenance, changed only intended seed/rate settings, and passed checkpoint checksum, strict reload, and finite-forward checks. No model-quality significance claim is made from this small sample. See [paired-seed-comparison.json](records/paired-seed-comparison.json) and `experiments/20260924T002008Z-paired-seeds/`. The notebook now reports the paired analysis alongside all twelve saved runs.

## September 25, 2026 — watch-it-learn comparison

Generated twelve unedited continuations (four fixed prompts across three model states) using verified local weights and tokenizer. The states are reconstructed seed-42 initialization, a separate 10-second model, and the configured five-minute baseline. No additional training was performed. The comparison preserves sampling settings, next-token probabilities, generated token IDs, replay prefixes, reference continuation scores, and provenance in [watch-learning.json](records/watch-learning.json).

Observed behavior: random initialization produces largely unrelated token fragments. Training yields more recognizable sentence and code structures, while the five-minute samples still drift across topics, repeat themselves, and fail the arithmetic prompt. This demonstrates learned text structure rather than reliable reasoning or chat competence. Different training budgets have different schedules; this is not a single-run timeline or an isolated causal test of duration.

Verification: 26 tests passed, including seeded generation, autoregressive feedback, context bounds, and rejection of nonfinite logits. Saved source, tokenizer, and checkpoint hashes were verified before inference.

## September 25, 2026 — corpus exposure and KJV audit

Recovered source attribution offline from seven pinned cached files, verified each source checksum, and reproduced both corpus file hashes from original rendered records and saved split membership. No dataset downloads or training were needed. Counts below use the existing tokenizer after the actual blank-line splitting, excluding BOS tokens. Dataset labels describe source families, not mutually exclusive semantic content: conversations can include code and math.

| Source | Available training content tokens | Corpus share | Five-minute exposure share | Current evaluation share |
| --- | ---: | ---: | ---: | ---: |
| nampdn-ai/tiny-math-textbooks | 7,971,161 | 36.26% | 37.42% | 18.96% |
| bigcode/the-stack-smol | 4,433,483 | 20.16% | 18.38% | 23.22% |
| nampdn-ai/tiny-codes | 4,410,672 | 20.06% | 20.51% | 25.78% |
| HuggingFaceTB/smoltalk | 2,874,734 | 13.08% | 13.22% | 25.40% |
| openai/gsm8k | 1,294,528 | 5.89% | 5.84% | 5.06% |
| microsoft/orca-math-word-problems-200k | 671,244 | 3.05% | 3.06% | 0.26% |
| EleutherAI/hendrycks_math | 330,510 | 1.50% | 1.57% | 1.33% |

The training corpus contains **21,986,332 content tokens** after loader preprocessing. The reference five-minute run (`experiment-20260923T235002Z-3c63ae`, 582 optimizer steps) saw **4,681,212 unique content token positions**, or **21.29%** of that total. Its 4,767,744 target slots also include 86,532 internal BOS tokens. There were no repeated content positions and no completed pass through the corpus. This is position coverage, not a claim that all repeated wording was removed.

The audit mirrored packing on CPU and compared every input and target tensor against the saved loader for all 582 training batches and all eight validation batches. Both streams matched exactly. The unused next batch prefetched by training is excluded from exposure.

**Structural finding:** 30,602 training source records become **412,970 blank-line fragments**; 30,324 source records are split. This separates question/answer pairs, paragraphs, conversation turns, and code blocks. Best-fit packing can reorder the resulting fragments, so related text need not remain adjacent. Whole-source-record train/validation membership remains intact; this finding does not imply cross-split leakage. It is a plausible contributor to incoherent output, not an experimentally established cause.

Cropping discarded only **447 tokens** across 447 events in this run. The more important measured issues are lost record structure, limited coverage, and evaluation composition. The 65,536-token evaluation stream covers **5.16%** of available validation content positions. Its token mix differs from both the training corpus and the full validation set; these token proportions are not the byte weights used by BPB.

**KJV located:** `kjv.csv` in the repository identifies itself as the Authorized King James Version. It has 31,102 verses, 66 books, and 1,189 chapters; verse IDs and within-chapter numbering are contiguous. The `EN-English/kjv.csv` copy is byte-identical. macOS download metadata identifies SourceForge's `biblesuper` project as the download origin. The text was not independently collated against another edition.

Tokenization of verse text alone yields **1,377,793 tokens**. A counting-only chapter reconstruction (remove pilcrow marks, join verse text with spaces, retain bracketed wording) yields **1,367,608 tokens**. There are 4,257 verses with paragraph markers and 14,249 with bracketed text; title, notice, CSV header, and numeric metadata should not become prose training examples. No KJV content was imported into the active corpus and no source files were moved or modified by this audit.

Recommended next experiment: preserve original record boundaries and context before changing mixture weights; keep the old evaluation available and add a representative frozen evaluation sample. If KJV is later included, group by chapter or larger units before splitting rather than randomly separating adjacent verses. Define token-based mixture weights explicitly and treat the new corpus/loader as a new protocol.

Evidence: [corpus-audit.json](records/corpus-audit.json), [kjv-audit.json](records/kjv-audit.json). Four new audit regression checks bring the suite to 30 passing tests. The notebook includes a source/exposure table. Existing training data, tokenizer, loader, configuration, and checkpoints remain unchanged.

## September 25, 2026 — combined intact-record corpus and first baseline

Built `data/mixed-v2/` from all seven pinned sources plus KJV and ASV. It contains 32,862 training records and 1,729 validation records. Original source records retain their previous split; 1,189 Bible chapters are grouped across translations, with 59 paired chapters reserved for validation. Duplicate root KJV is not ingested separately. Source files remain in their supplied locations.

Existing question/answer records are formatted as `User:` / `Assistant:` exchanges; conversations retain turn order and roles. Response-only records and Bible chapters remain reading material. Blank lines, source code, and explanatory context stay within their original records. This is full-token prediction training, not assistant-only loss.

Trial token targets: code 30%, math 30%, conversations 25%, and Bible 15%. Deficit scheduling interleaves complete tokenized records and cycles groups independently. A baseline-sized prefix measured 29.987%, 29.993%, 25.012%, and 15.008%, respectively. A 65,537-position validation prefix measured 29.316%, 29.640%, 25.991%, and 15.053%. These include BOS and reflect sampling, not raw pool sizes. Long records continue across fixed context windows without dropping tails; context remains limited to 2,048 tokens.

The tokenizer is unchanged and hash-verified. Runner schema 3 snapshots the new loader while preserving legacy source/cache behavior. Corpus records, membership, tokenizer, and pretokenized arrays are checksum-verified; parallel chapter overlap is rejected. Twenty-four sampled records were re-encoded and matched the token pools. The new configuration lives in `experiments/mixed-v2.json`; root `experiment.json` keeps the old baseline.

Verification: 36 tests passed. A 10-second smoke run (`experiment-20260925T080354Z-d23517`) completed 31 steps. The full five-minute run (`experiment-20260925T080426Z-b7e4ac`) completed **599 steps**, processed **4,907,008 tokens**, and scored **BPB 1.1889983629** over 65,536 evaluation tokens. Its checkpoint checksum, strict MPS reload, finite-logit generation, and reference-loss checks passed. Four unedited fixed-prompt continuations are saved. This is a new protocol and evaluation distribution, so the lower numerical score is not a controlled improvement claim over v1. No general assistant competence is established.

Evidence: [mixed-v2-manifest.json](records/mixed-v2-manifest.json), [mixed-v2-verification.json](records/mixed-v2-verification.json), [mixed-v2-samples.json](records/mixed-v2-samples.json). Weights are a starting hypothesis. Semantic overlap between related passages or datasets is not eliminated; independently cycling groups can repeat examples during longer runs, and causal attention can cross document boundaries.

## September 25, 2026 — miniature-world lesson 1

Added a deterministic people/rooms/objects simulator and an executed teaching notebook in `lessons/`. The first exercise traces a carried object, a dropped object, and an unknown location. Events validate preconditions before mutation; carried objects resolve their locations through the carrier. The notebook connects dictionaries, state transitions, indirection, and invariants to future supervised training examples.

Verification: all 44 repository tests passed, including eight new simulator tests covering carried and dropped objects, invalid actions, unknown locations, carrier ownership, independent snapshots, and ambiguous names. All six notebook code cells executed successfully with their assertions. The saved [example trace](records/mini-world-example.json) is simulator ground truth, not model output. No training was launched; dataset generation, held-out evaluation, and model comparison remain next steps.

## September 25, 2026 — session handoff and structure review

Added root `AGENTS.md` and `docs/RESUME.md` to preserve the learning goal, decisions,
verified stopping point, and next task across sessions. Added `docs/STRUCTURE.md`
with file ownership and conventions for future dataset/evaluation work. Updated
`program.md` to remove outdated automatic BPB-search and commit instructions and
align it with deliberate learning and checked behavioral evaluation. Linked the
handoff from the README, guide, and learning track; made root `AGENTS.md` trackable.

Reviewed the current layout, fourteen local runs, baseline metric records, and
checkpoint presence. No empty top-level directories needed removal. Kept source,
data, and run paths intact to preserve imports and provenance. Local ignored data
and weights are not backed up by Git; documentation changes are not yet committed.
No model training was launched during this review.

## Current state and evidence policy

The operating setup consists of the versioned corpus, tokenizer, fourteen completed runs (including one recovery test), a source snapshot and checkpoint per run, and regression tests. The notebook lists runs chronologically and groups comparisons by matching provenance and budgets. It never fabricates missing historical outcomes.

Append future measured runs and meaningful changes here with a date, source/run identifier, and verification result. Keep instructions in the guide and raw evidence in `records/` or `runs/`. Changing a corpus, tokenizer, or evaluation protocol creates a new baseline.

## September 25, 2026 — Lesson 1 prediction and miniature-world dataset

The user correctly explained that a dropped key remains in the kitchen and no
longer has Leo as its holder. Added reproducible simulator-based dataset generation
and exact-answer scoring, with a documented [v1 protocol](MINI_WORLD_EVALUATION.md).
Generated 1,200 training stories and 400 each for development and final test.
Reserved pickup pairs, long stories, and unknown-location questions have explicit
rules; all labels replay through the simulator, and exact stories cannot cross
splits. A full regeneration matched all three split files byte for byte.

All 50 repository tests passed, including six new dataset/scoring tests. The
training-majority answer `hall` achieved 102/400 (25.5%) on development. Final-test
scoring without its explicit unlock flag was rejected as intended; no final-test
accuracy was computed. Saved a manifest, development preview, and baseline report
under `docs/records/`. No training, commit, push, or backup was performed.
Training integration, tokenizer/context checks, loss, budget, and success criterion
remain to be defined. The fixed-template and easy unknown-cue limitations are
recorded in the protocol; these data do not establish general reasoning ability.

## September 25, 2026 — first answer-only specialist training

Implemented the miniature-world adapter, bounded snapshot runner, and fixed
[training protocol](MINI_WORLD_TRAINING.md). Reused the existing GPT implementation
and hash-pinned tokenizer with a fresh 3.539M-parameter, two-layer specialist.
Masked prompt/padding targets, trained answer plus stop token, shuffled stories,
checked context fit without truncation, and evaluated free greedy continuations.

Smoke run `mini-world-smoke-20260925T091149Z-998e5b` memorized 8/8 training examples
in 200 updates / 9.29 seconds and passed the predeclared loss/accuracy gates.
Full run `mini-world-train-20260925T091214Z-698bc1` completed 2,000 updates in 140.51
training seconds. Development accuracy was 55.5% versus 25.5% majority baseline:
familiar 56%, reserved pair 52%, long 14%, unknown 100%. The predeclared criterion
failed. Long examples received `unknown` predictions 63% of the time despite known
answers; no output-format failures were observed.

All 55 tests passed. Verified saved source/input/result/checkpoint checksums,
independent prediction rescoring, and strict checkpoint reload with matching
generation. Neither run snapshot contains final-test stories, and final-test
accuracy remains unmeasured. End-of-run MPS driver allocation reached ~13.09 GiB
versus ~103 MiB live tensors; investigate before scaling on 16 GB hardware.

Saved portable [smoke](records/mini-world-smoke.json),
[training](records/mini-world-first-training.json), and
[error](records/mini-world-first-errors.json) records. Inputs, source, tokenizer,
configuration, predictions, and checkpoints remain under ignored `runs/`.
No commit, push, backup, or extra experiment was performed. Next task is a
controlled development diagnosis of long-story errors, not automatic retraining.

## September 25, 2026 — measured MPS cache and retained allocation

Added `scripts/measure_mini_world_memory.py` with a 240-second worker bound and
300-second supervisor limit. A first attempt exposed a hook-return bug; corrected
it and added a regression test before rerunning. Failed snapshot retained.
Successful diagnostic `mini-world-memory-20260925T092139Z-c2c6bc` took 73.09 seconds.

Driver allocation reached 10.88 GiB during initial evaluation, before training,
and 12.60 GiB after 200 temporary updates. Clearing cache with optimizer live
reduced it to 5.55 GiB; releasing optimizer and clearing again yielded 2.50 GiB.
Repeated saved-model evaluation settled at 5.37 GiB without monotonic growth over
these passes. All 400 original development predictions matched on three passes.
Deleting all models and clearing left zero tensors but 2.28 GiB driver allocation;
a fresh process afterward reported only 393,216 driver bytes.

Most observed allocation was reclaimable; residual driver/framework retention
is unexplained by these counters. No proof against a leak or guarantee for larger
runs is claimed. This probe had 200 updates rather than 2,000; samples were
synchronized stage/forward measurements, not continuous peaks. All 56 tests
passed, provenance hashes verified, source checkpoint unchanged, no temporary
weights saved, and final test untouched. Saved [measurements](records/mini-world-memory.json).
Next: apply and verify phase-boundary cleanup before scaling, then return to
long-story behavioral diagnosis. No commit, push, or backup performed.

## September 25, 2026 — automatic phase-boundary memory cleanup

Added `mini_world_memory.py` and integrated measured cleanup in the specialist
runner after initial evaluation, after training-state release, after checkpoint
save/model release, and after reload-model release. The runner snapshots the helper
and records before/after memory. Training math, generation, and dataset unchanged.

Updated-runner smoke `mini-world-smoke-20260925T092606Z-840b4e`: 200 steps in 7.30
seconds, 8/8 correct, predictions matching prior smoke, reload verified, zero live
GPU tensors at completion. All 56 tests pass. Cleanup diagnostic
`mini-world-memory-20260925T092628Z-4fbfb4` verified all 400 original saved-model
answers on three passes. After 200 updates driver allocation measured 4.57 GiB,
versus 12.60 GiB in the earlier diagnostic. Source/input/result hashes verified.

Initial evaluation still spikes to 10.88 GiB before cleanup; residual allocation
in the diagnostic remains 2.28 GiB with zero live tensors. No full-budget rerun or
claim about larger-workload peak memory. Original runs/checkpoints preserved,
final test untouched, no commits or publication. Saved
[cleanup verification](records/mini-world-cleanup.json). Next return to long-story
behavioral diagnosis before changing the learning experiment.

## September 25, 2026 — paired story behavioral diagnosis

Added `scripts/diagnose_mini_world.py`. Compared all 100 familiar and 100 long
development stories unchanged, compacted, and with 16 irrelevant moves before
or after. Simulator verified every variant's legal events and unchanged label.
The user predicted both padding positions would hurt about equally.

Original familiar/long accuracy 56%/14%; compact 79%/42%; prefix 0%/9%; suffix
0%/0%. Both padded familiar groups predicted unknown on all 100 examples. The
worked long-story error changed from unknown to correct hall when compacted.
All 200 original predictions matched the saved checkpoint outputs. Maximum prompt
481 tokens, no truncation, no model training, and no final-test access.

All 57 tests passed; source/input/result/example hashes verified. Saved snapshot
`mini-world-behavior-20260925T093038Z-f25d14`, [protocol](MINI_WORLD_DIAGNOSTIC.md),
and [portable results](records/mini-world-behavior.json). Completed original runs
unchanged. This is exploratory paired evidence of fragility, not an isolated
mechanism or independent test. Next proposed intervention is training-only
length/distractor augmentation with fixed development evaluation. Not yet run.

## September 25, 2026 — single-event rule probes versus shortcuts

At the user's request, tested whether the model correctly changes its answers
when one crucial event changes. Added `scripts/probe_mini_world_rules.py` with
same-length paired stories, simulator labels, balanced rooms, familiar pickup
pairs, and an unrelated final room to defeat a last-room heuristic. No exact
training overlaps. Enumerated 252 carrier-movement and 252 drop/carry pairs.

Both correct: 5/252 (2.0%) carrier-movement, 90/252 (35.7%) drop/carry, 95/504
(18.8%) overall; individual accuracy 492/1008 (48.8%). A carrier-final-room shortcut
ignoring drops scored 75% individually and 50% on pairs. Random pair expectations
are 11.1% for independent three-room guesses, 16.7% for guesses constrained to
different rooms. These expectations do not establish statistical significance;
the synthetic templates are correlated. Some useful event sensitivity exists,
but reliable tracking rules are not demonstrated.

All 58 tests passed. Snapshot `mini-world-rules-20260925T093518Z-c7ed6d`, verified
input/source/result/example hashes, [protocol](MINI_WORLD_RULE_PROBE.md), and
[portable results](records/mini-world-rule-probe.json). No new training, final-test
access, commits, or publication. Next proposal: training-only carrier/drop matched
examples with distractors, excluding these probe examples and keeping dev fixed.

## September 25, 2026 — matched-contrast data experiment failed criteria

Implemented `scripts/build_mini_world_contrasts.py`, a separate 1,200-story training
recipe with 480 retained familiar, 240 unchanged unknown, and 240 new matched pairs
(480 examples). Fixed model/optimizer/seed/update limits and predeclared improvement
and regression criteria in [protocol](MINI_WORLD_CONTRASTS.md). Verified reserved
pair exclusion, simulator answers, exact dev/probe disjointness, byte-identical
rebuild, and unchanged development checksum. Final test not read or copied.

Run `mini-world-train-20260925T094450Z-518faa` completed 2,000 updates in 119.83
training seconds. Dev 56.75% versus 55.5%; familiar 57%, reserved 52%, long 20%,
unknown 98%. Rule probe `mini-world-rules-20260925T094715Z-38fcb1`: carrier 3/252,
drop/carry 110/252, overall 113/504 both-correct pairs. Original counts were 5,
90, and 95 respectively. The new recipe failed both its improvement criteria and
the original reliability target. No automatic retraining or architecture change.

All 59 tests passed; input/source/checkpoint/result hashes verified, development
independently rescored, strict reload reproduced 16 outputs, and all 1,008 probe
inputs/labels/IDs matched baseline. Saved [result](records/mini-world-contrasts-result.json)
and [manifest](records/mini-world-contrasts-manifest.json). No commit/push or test
set evaluation. Next check fit on training pairs before deciding more steps versus
more layers; do not confuse training fit with generalization.

## September 25, 2026 — training fit and depth comparison

Added `--training-fit` to the rule-probe script, explicitly labelling seen-example
accuracy. Two-layer fit: carrier pairs 8/120, drop/carry 70/120. Based on this weak
fit, ran one predeclared four-layer comparison with unchanged contrast dataset,
optimizer, seed, and 2,000-update/300-second limits. Training completed 2,000 updates
in 164.35 seconds, 4,980,872 parameters and the same 88,794 supervised tokens.

Four-layer training fit improved to 25/120 carrier and 96/120 drop/carry pairs.
Unseen carrier stayed 3/252; unseen drop/carry fell to 97/252. Development fell to
54.75% from 56.75%. Every predeclared promising gate and original reliability
target failed. No further run or automatic parameter search launched.

All 59 tests passed; exact fit/probe memberships, provenance hashes, independent
dev rescoring, and strict reload verified. Saved [depth protocol/results](MINI_WORLD_DEPTH.md)
and [portable evidence](records/mini-world-depth4.json). Training run
`mini-world-train-20260925T095245Z-13eb73`; fit `mini-world-fit-20260925T095558Z-4ce482`;
probe `mini-world-rules-20260925T095605Z-ce4d23`. Final test unopened; previous
runs unchanged; no commits/publication. Next propose a carrier-only curriculum
with held-out role/order checks. User explicitly prioritizes learned tracking
before a tool-assisted cross-checking interface.

## September 25, 2026 — minimal carrier curriculum stage 1

Implemented `scripts/build_carrier_curriculum.py` and a separate two-layer config.
Five-event stories isolate carrier/other-person movement. An explicit other-person
setup avoids duplicate positive stories leaking across splits. Reserved directed
roles and reversed setup order define three dev groups. All labels/pairs replay
through the simulator, all stories unique and labels balanced. No drops, extra
objects or padding; original final-test data unopened.

Training `mini-world-train-20260925T100251Z-a545b1`: 2,000 updates, 74.53 seconds.
Seen fit 334/336 individual, 166/168 pairs. Dev roles 148/168 individual, 64/84 pairs;
order 322/336 individual, 154/168 pairs; both 152/168 individual, 68/84 pairs.
Overall 622/672 (92.6%) and 286/336 pairs (85.1%). The fixed stage gate FAILED
because role/joint holdouts missed thresholds; no complexity or extra run added.
This simpler distribution is not directly comparable to prior mixed-dev scores.

All 61 tests passed, rebuild byte-identical, provenance hashes and independent
dev rescoring verified, strict reload matched 16 answers. Fit snapshot
`mini-world-fit-20260925T100435Z-79e1de`. End live tensors zero, driver ~348 MiB.
Saved [protocol](CARRIER_CURRICULUM.md), [manifest](records/carrier-curriculum-manifest.json),
and [results/errors](records/carrier-curriculum-result.json). Next a separate
longer-training comparison on unchanged curriculum and gate. No commits/pushes,
no final-test evaluation, and cross-checking tool remains deferred.

## September 25, 2026 — fixed longer carrier training comparisons

User predicted better training fit but little unseen-role gain. Ran fresh seed-42
5,000-update (184.80 seconds) and 10,000-update (376.64 seconds) comparisons with
identical data, source, architecture, optimizer and evaluation. Both reached
168/168 training pairs. Unseen-role pairs: 64/84 and 65/84 versus baseline 64/84;
order: 137/168 and 159/168 versus 154/168; both: 69/84 and 67/84 versus 68/84.
Overall unseen individual accuracy 89.6% and 93.3% versus 92.6%. Neither passed
the original stage gate. No drops/distractions added; no further runs queued.

All 61 tests passed. Verified snapshot/input/checkpoint/result hashes, unchanged
non-budget settings/source/data, independently rescored dev and training-fit
predictions, and strict reload matches. Final test untouched. End memory zero
live tensors / 365,264,896 driver bytes in both runs (not peaks). All artifacts
remain local and uncommitted. See [protocol and run IDs](CARRIER_CURRICULUM.md) and
[full evidence](records/carrier-curriculum-longer.json). Next proposed comparison
is one seed-43 replication at 5,000 updates to examine role-specific variability.

## September 25, 2026 — carrier curriculum seed replication

Completed the single authorized seed-43 replication at 5,000 updates in 182.30
seconds, with identical non-seed settings/data/source. Training pairs 100%;
unseen-role pairs 96.4% versus seed-42 76.2%; order 81.0% versus 81.5%; joint
86.9% versus 82.1%. Overall individual 93.2%. Passed role gate, failed order/joint;
stage 1 remains incomplete. All 20 old role errors fixed but three new Maya/Leo
errors appeared. User predicted most pairs would become reliable; supported for
roles, not all groups. Two seeds do not establish typical reliability.

Run `mini-world-train-20260925T103202Z-e246a0`, fit
`mini-world-fit-20260925T103518Z-d8d445`. All 61 tests pass, snapshot/hash checks
and independent rescores pass; reload matched 16 predictions. Final test untouched.
End MPS live 0 / driver 365,264,896 bytes (not peak). See
[protocol](CARRIER_CURRICULUM.md) and [record](records/carrier-curriculum-seed43.json).
Next proposed experiment varies training setup order without including held-out
roles/order or changing the dev examples. No further run queued; uncommitted.

## September 25, 2026 — two legal training setup orders

Added `scripts/build_carrier_orders.py`, three invariant tests and two configs.
Retained 336 original training stories plus 336 other/carrier/place variants;
dev remains byte-identical and all role/order holdouts intact. User predicted
one seed would benefit more. Ran exactly 5,000 updates per seed, 42 and 43.
Unseen-order pair accuracy rose 81.5% -> 98.2% for seed 42 and 81.0% -> 84.5%
for seed 43. Joint pair accuracy 82.1% -> 82.1% and 86.9% -> 96.4%. Training
pairs 100% and 88.4%. Both failed the full original gate: 42 joint; 43 fit/order.
No complexity added or further runs queued. All 64 tests and provenance, replay,
leakage, deterministic rebuild, rescore and checkpoint checks pass. End MPS zero
live / 365,264,896 driver bytes per run (not peak); final test untouched.

See [protocol and run IDs](CARRIER_ORDERS.md), [manifest](records/carrier-orders-manifest.json),
and [full results](records/carrier-orders-result.json). Next proposed check is
a fixed 10,000-update comparison on this dataset to approximately match prior
repetitions per unique story; not yet launched. Changes remain local/uncommitted.

## September 25, 2026 — separate specialist teaching and assistant data

User chose both tracks, kept separate. Created 672 simulator-verified teaching
examples from existing training-only stories with explicit holder/location/answer
targets. Downloaded a pinned SmolTalk pilot: 512 accepted conversations from 518
source-train rows, 456 train / 56 validation. Exact-prompt split, schema/length
checks, source card and hashes preserved; factual quality not independently
verified. Neither messages format is wired into the old answer-only trainer.
66 tests pass; exports, replay and hash checks pass. No training/model download,
no final-test access, no commit. See [data tracks](TRAINING_DATA_TRACKS.md).

The assistant download worker lingered after manifest output; terminated only
that task-owned worker (exit 143). Reverified saved hashes afterward. Data is
intact; downloader shutdown remains a limitation before future fetches.

## September 25, 2026 — explicit state targets and genuine checkpoint continuation

Implemented separate state-target adapter/scorer, full training-state checkpoints
and immutable resume runner. 72 tests pass, including exact CPU Adam/dropout/batch
continuation and malformed/wrong-state scoring. MPS smoke 2 -> 4 updates verified
optimizer steps, changed weights, all dev generations and next batch.

Ran seeds 42/43 fresh 2,500 then resumed to 5,000 with original model/data/optimizer.
Both training-state fits perfect. Both-correct dev pairs regressed from 93.5% to
72.3% (42) and 91.4% to 87.5% (43), although order-only became 100% in both. Holder
correctness 96.4%/100% did not ensure correct holder-room tracking. Neither passed
gates. Keep continuation, do not promote state targets as an accuracy improvement.
No RL, auto practice loop, assistant training or final-test access. ~Sixfold target
tokens means this was update-matched, not compute-matched. All hashes, rescores,
parent/child checkpoints and reload checks pass. End live GPU tensors 0.
See [protocol/run IDs](TRACKING_STATE_TRAINING.md), [results](records/tracking-state-result.json),
and [resume smoke](records/tracking-state-resume-smoke.json). Next proposed work
is a training-only person-location subtask with preserved evaluation holdouts.
No more runs queued; local changes remain uncommitted.

## September 25, 2026 — learned event-by-event traces

User approved a checkable state after every event. Built 672 training-only simulator
traces, strict whole-trace/step/answer metrics, and a separate resumable snapshot
runner. 79 tests pass; teaching rows reproduce exactly. A slow first smoke was
interrupted. The next completed smoke exposed 18.2GB sampled MPS driver allocations;
evaluation cleanup every eight generated tokens brought the final smoke sample
maximum to 2.92GB. All three snapshots preserved; no OOM was observed.

Exactly two fresh seeds, 42/43, completed 5,000 updates in 262.05/266.12 training
seconds. Same tiny model and same stories. Both fit all training states/answers,
but strict dev pairs were 73.8%/70.2%, versus answer-only 93.5%/91.4%. Complete
trace-plus-answer accuracy was only 14.3%/11.9%; neither passes any dev gate.
Every valid unseen-order trace errs already at step1, often copying a familiar
setup. Even post-hoc scoring of the answer line alone remains below answer-only
baselines (84.1%/89.0% individual versus 96.1%/95.7%). More output did not make this
model reliable. This is not a general disproof of reasoning training.

Both run hashes, scores, 5,000 Adam counters/batches and 16 reload generations
verified. Full-run maximum sampled driver allocations ~5.54GB, end live tensors0,
driver ~2.12GB. About 14.3x answer-only target tokens: not compute-matched.
[Protocol and run IDs](TRACKING_EVENT_TRACES.md), [full results](records/tracking-trace-result.json),
[smoke evidence](records/tracking-trace-smoke.json). Next proposed step is isolated
single-event state transitions with overlap audits and own-state chained evaluation.
No further runs queued, RL, assistant training, final-test access, commits or pushes.

## September 25, 2026 — one-event updates and own-state chaining

User predicted reliable whole-story tracking. Exported 3,360 transitions from 672
training stories; 870 unique inputs. Audited zero whole-story overlap and 1,152/3,360
naturally shared dev transition instances. Added a separate local-update runner,
strict own-state chained evaluation and gold-state diagnostic. 86 tests pass.
GPU smoke and both bounded fresh seeds completed; 5,000 updates in 189.34/197.76
training seconds, about 888k supervised tokens. No budget extension or new stories.

Both training fits 100%. Chained final answers 71.3%/62.1%; all states + answer 11.9%/14.3%.
Neither passes dev gates. Isolated seen inputs 100%, unseen 48.2%/50.9%, even with
correct previous states. Pickup updates 100%/96.4% show partial rule transfer.
Both fail object-first initial states; training coverage has no placement with both
people unknown. This suggests a balanced legal-state curriculum with a fresh
holdout, not longer training on the same correlated examples. Proposal only.

All hashes, exports, audits, scores, Adam/batch counts and 16 reload histories per
seed verified. Full-run maximum sampled driver ~2.89GB, end tensors 0 / driver ~0.64GB.
[Protocol/run IDs](TRACKING_TRANSITIONS.md), [results](records/tracking-transition-result.json).
No RL, assistant work, final-test access, commits, pushes or further queued runs.

## September 25, 2026 — entity-memory architecture pilot

User skipped data expansion and chose architecture/representation. Built a
562-parameter neural entity/value scorer and learned relational answer readout,
with canonical parser, typed slots and shared weights. Same training stories and
transitions; all local dev update features map to seen training patterns, while
1,008 full input combinations are new. This important scope limit was recorded
before training. No gold state or simulator answer enters primary inference.

Both fresh seeds 42/43 completed 5,000 CPU updates (~1.96 training seconds each),
and achieved 100% on all 672 dev stories, every intermediate state/answer and all
336 pairs. Both pass every development gate. Random and zero-weight controls
score 0% final accuracy; both neural heads trained. 93 tests pass, all hashes and
scores verified, all dev/isolated generations and controls rerun from checkpoints.

This is a structured specialist success, not general-language or unseen-primitive
reasoning, and not a compute/representation-matched GPT comparison. Parser and
relational features supply strong prior structure. Final test unopened. No GPU
used, new resume CLI, data expansion, RL, assistant work, commits or pushes.
[Architecture/run IDs](ENTITY_TRACKER.md), [full evidence](records/entity-tracker-result.json).
Next proposed task: freeze weights and stress-test longer/repeated-move stories
and renamed entities/rooms within the supported rules. No further runs queued.

## September 25, 2026 — frozen entity tracker long-story stress check

User predicted reliable local-rule repetition. Without retraining, both frozen
seeds passed all 432 stories at lengths 10/25/100, all 19,440 states and answers,
and 216 counterfactual pairs. Half are renamings of 216 base trajectories; all
9,720 mapped event comparisons matched. No independent-trial confidence claim.
The suite includes four unseen entity-local structural patterns, 39 unseen full
patterns and 5,912 events that leave state unchanged. No whole-story train/dev overlap.

Only an independent variable-length evaluator was added. Model, parser, features,
weights and original runner unchanged. 97 tests pass; deterministic dataset,
simulator labels, scores, coverage, renaming and all snapshot/parent hashes verified.
All tensors unchanged, zero optimizer updates. Still only two people/one object/
three rooms and legal canonical move/place/pickup events; no final-test access.
[Stress protocol/run](ENTITY_STRESS.md), [results](records/entity-stress-result.json).
Next proposed capability is a bounded drop-action extension; no extra run queued,
training, commits, pushes or assistant work performed.

## September 25, 2026 — curated data and language-to-tracker comparison

User authorized downloading/mixing suitable corpora and approved data curation
plus the hybrid recommendation. Prediction: better data alone is enough.
Created simulator-checked 672-story curated training pack and 240-story dev suite,
with counterfactual pairs and separate wording/order/length transfer groups.
Ran three pipeline checks and six fixed 2,000-update fresh GPTs, seeds42/43.

Original-data direct accuracy 45.0%/39.6%; curated-direct 91.3%/55.0%; hybrid
60.0%/79.6%. Paired accuracies respectively 5%/5%, 83.3%/19.2%, 60%/61.7%.
Curation improves both seeds by >=5 points; hybrid has no consistent advantage;
no arm passes all reliability gates. Both hybrids perfect on familiar wording,
new orders and length15, but unseen wording breaks extraction. Oracle-event
tracker diagnostic perfect; never substitute that score for end-to-end results.
Curated seed43 fits only69.8% of training, leaving duration/optimization unresolved.
No adaptive extra runs. [Protocol/results](CURATED_TRACKING.md) and
[verified record](records/curated-tracking-result.json) retain exact run IDs.

Prepared separate 20M candidate: bounded TinyStories download plus arithmetic
and tracking, 2,845 train/467 validation records, 322,497 stored train tokens.
Source/card/license/revision/hashes saved, deterministic record/token reproduction
and loader/packing checks passed. No 20M training. Editorial spot check exposed
quality defects; arithmetic audit fixes a stricter38-example primary task subset
before future evaluation, since60 validation exercises expose reversed operands.
[Candidate scope and remaining work](SMALL_LANGUAGE_CURRICULUM.md).

105 tests pass. Source/data/checkpoint/output hashes, simulator labels, optimizer
counts, saved scores and full hybrid tracker replay verified. Four GPT reload
examples per run (not full reporter regeneration). Frozen tracker unchanged;
original final test untouched. Max sampled MPS driver4.084GB, end live tensors0;
not continuous peaks. All local/uncommitted, no running jobs. Next proposed task:
verified faithful continuation for a bounded longer-training curated-direct
comparison; current new runner saves full state but has no resume CLI yet.

## September 25, 2026 — faithful curated-direct continuation to 5,000 updates

User approved continuing both curated-direct seeds, predicting perfect training
fit with remaining unseen-story difficulty. Separate adapter restores original
Adam/batch/RNG state and copies parent source/data into new immutable snapshots.
Both seeds completed 3,000 additional updates, reaching 5,000 total. Seed 42 dev
219/240 → 220/240, pairs 100/120 → 101/120; seed 43 dev 132/240 → 183/240,
pairs 23/120 → 71/120. Both training 672/672 and 336/336 pairs. Neither passes every
reliability gate. Seed 42 regressed 43/48 → 41/48 on combined wording/order holdout.
Prediction supported within this finite suite; training fit alone is insufficient.
[Protocol and run IDs](CURATED_CONTINUATION.md),
[verified evidence](records/curated-continuation-result.json).

Adapter verification required fixing shared in-memory Adam state and documenting
float32 GPU differences. Nine disposable diagnostic snapshots retained (five
failed checks, four completed); final accepted checks preserve exact restored
state, batches/RNG/parent answers with post-update model/Adam tolerances 1e-6/1e-7.
No diagnostic branch became a full-run parent. No deterministic-mode change in
full training. Both full runs remain faithful checkpoint continuations, not a
claim of bitwise GPU reproducibility. All 240 parent and final dev outputs verified
on reload, all batch/token counts and scores independently recomputed. 109 tests
pass. Maximum sampled driver 4.183 GB, end live tensors zero; not continuous peaks.
No original snapshot, final test, 20M data or frozen tracker changed; no jobs remain.
Next proposed task is broader extraction-language data with fresh syntax/phrase
holdouts; no automatic longer run or architecture sweep.

## September 25, 2026 — broader language on fixed tracking trajectories

User approved broader extractor language and predicted reliable new syntax/verbs.
Expanded three to twelve authored forms per action, preserving the exact 672
training trajectories, 5,712 event occurrences and target sequence. Fresh primary
suite: 240 stories, split into familiar/syntax/lexical/both/long groups; old 240
retained separately as diagnostics. No original final-test access.

Two fresh extractors, seeds 42/43, completed 2,000 updates with target counts exactly
matching old extractor baselines. Baseline→new primary accuracy 25.4%→60.8% and
42.1%→69.2%; pooled improvement gate passes but reliability fails. Familiar/long
forms 100% in both, novel syntax 52.1%/89.6%, novel verbs 20.8%/27.1%, both 31.3%/29.2%.
New-verb accuracy regressed in BOTH seeds. Post-hoc unseen-language-only accuracy
36.1%→34.7% and 43.1%→48.6%; do not present pooled gains as reliable language transfer.
Both fit training perfectly. Valid-but-wrong extracted events invent schema
entities absent from the sentence; typed validity is insufficient.

[Protocol and run IDs](EXTRACTION_LANGUAGE.md),
[verified results](records/extraction-language-result.json). 114 tests pass;
source/data/output/baseline hashes, fixed targets, matched budgets, Adam counters,
all scores and full tracker replay verified. Baselines reproduce all 240 old
answers; new models reload-check four examples. Max sampled driver 1.629 GB,
end live tensors zero; phase samples only. One smoke and two full runs completed;
no active jobs, commits, or parent/frozen/20M changes. Next proposed experiment:
structured action/argument selection grounded in visible sentence references,
with no hardcoded action oracle and a bounded comparison before any training.

## September 25, 2026 — structured extraction heads

Implemented supervised action classification plus two learned pointers to observed
schema entity mentions; same GPT backbone with vocabulary head removed, 2,523,591
parameters. User predicted both action and argument selection become reliable.
Two fixed fresh2,000-update runs, exact same32,000 training-event exposure as broader
generative baselines, same frozen tracker. No gold inference inputs/type-based
action masks. Same data, different heads/loss/parameter count, not equal compute.

Newer-suite answers60.8→88.8% and69.2→93.3%; unfamiliar-only34.7→81.3% and48.6→88.9%.
New-verb group100% both. Neither reliability gate passes; strict improvement gate
fails because seed43 syntax89.6→83.3%. Seed42 older wording/both diagnostics regress
23→11/48 and23→9/48; seed43 improves them. Prediction not established across wording.
All training stories/triples correct; event accuracy can conceal story failures.
Success on new verbs may exploit unique entity-type signatures, not verb semantics.

Runs `structured-extraction-20260925T144330Z-9c663d` / `...144513Z-824b5b`, smoke
`...144216Z-cf0f15`. 119 tests pass. All480 development outputs/histories reload
identically; provenance, regenerated data, Adam/batch accounting and full saved-event
tracker replay verified. Training72.62/73.56sec; maximum phase-sampled MPS driver
227,000,320bytes, final tensors0. No original final-test access or20M changes.
[Full protocol/results](STRUCTURED_EXTRACTION.md), [record](records/structured-extraction-result.json).

Next proposal: frozen sentence/entity-swap diagnostic to isolate syntax versus
identity-dependent failures before choosing another curriculum. Not queued.
All changes local/uncommitted; ignored weights/data remain outside Git backup.

## September 25, 2026 — frozen entity-swap diagnostic

Completed authorized diagnosis with zero updates, both structured checkpoints,
5,280 local prompts each; all familiar entity combinations, ordered schemas and60
existing action-specific templates. No user prediction received before scoring.
Run `entity-swaps-20260925T145350Z-be4126`. Trained/lexical forms100% both. Syntax
92.4%/97.7%, both_new94.3%/95.5%, older wording88.3%/95.5% exact local triples.
55/56 templates entirely correct;5/4 mixed, none wholly wrong. Failures depend on
entity/context within certain structures. Seed43 Leo→Maya changes correct pickup
to placement with reversed roles. Seed42 irrelevant schema-object book→key can
flip an unchanged movement sentence from correct to wrong. Schema name-order
reversal has zero correctness flips. This is a diagnostic, not model improvement.

122 tests pass. Full parent development event predictions reproduced; weights
unchanged; hashes, deterministic grid and scores verified. Max sampled driver
0.198GB; final parameter loop reference retains65,536 tensor bytes until normal
process exit. No active jobs, final-test access or20M changes. All local/uncommitted.
[Protocol/results](ENTITY_SWAP_DIAGNOSTIC.md), [record](records/entity-swaps-result.json).
Next proposal: balanced training-template entity/context augmentation with fixed
model/loss/update budget and predeclared holdouts. No training queued.

## September 25, 2026 — balanced entity/context training fails transfer gates

Completed the authorized fresh two-seed training comparison. Balanced all1,584
training-template entity/context prompts while preserving5,712 occurrence IDs,
action/template schedule, architecture/loss/optimizer and2,000-update budget.
Actual supervised updates, not just diagnosis. No prediction received before scores.

Both fit balanced training events/original stories100%, but unfamiliar story
accuracy81.3→33.3% and88.9→51.4%. New predeclared syntax confirmation72.5→68.3% and
0.8→0%; old240 diagnostic stories improve to100% both. All acceptance/reliability
gates fail. Reject as replacement; retain previous structured baselines. Reduced
swap flips sometimes reflect uniform failure: seed42 relative movement0/144,
seed43 relative pickup0/48. Better identity coverage alone did not teach syntax.

Runs `balanced-extraction-20260925T150127Z-cf052e` and `...150327Z-c56b12`; smoke
`...150013Z-97265f`.125 tests pass, provenance/data regeneration, matched exposure,
Adam counts and full old/fresh tracker replay verified;720 development outputs
reproduce after reload.71.88/73.39 seconds training,32,000 events/96,000 labels each.
Max sampled driver0.260GB, end live tensors0. No active jobs, final-test/20M changes,
commits or publication. [Protocol/results](BALANCED_EXTRACTION.md),
[verified record](records/balanced-extraction-result.json).
Next proposal: syntax-focused curriculum with explicit role variation and a
predeclared compositional holdout; not implemented or queued.

## September 25, 2026 — consolidate evidence and pause training

User challenged repeated recommendations and accepted a pause to consolidate
results. Explicitly chose generalization to unfamiliar natural-language wording.
Added [research decision](RESEARCH_DECISION.md) and [baseline record](records/research-decision.json):
retain both earlier structured checkpoints as research comparators, reject balanced
replacements, acknowledge all reliability failures and the baseline's poor new
confirmation. No claim that combining models/training will preserve their gains.

Define a written falsifiable case before another run, grouped language holdouts,
per-stratum/two-seed acceptance and explicit stopping rules. One failed accepted
batch stops that line; no adaptive extensions or automatic variants. The syntax
curriculum is a candidate only. Updated handoff and operating discipline to remove
contradictory next-run suggestions. New training/inference: none. Rechecked393 file
hashes in five completed snapshots; unchanged. Prior125-test result not rerun for
this documentation-only task. Final test/20M/weights unchanged, local/uncommitted.

## September 25, 2026 — defined-format drop capability

User explicitly chose reliable defined-format tracking and one capability at a
time, superseding the earlier unfamiliar-language objective/pause. Implemented
drop support in a separate small tracker:562→626 parameters, drop feature plus
generic candidate/subject-state relation. Deterministic canonical parser; state
transitions/readout learned. Existing simulator already supports drop; unchanged.
Warm-started both earlier tracker seeds, zero new columns to preserve initial old
predictions; fresh AdamW.5,000 CPU updates (~2.10sec), no adaptive extra runs.

Both pass strict100% gates:624 legal local transitions (24 drops, initially0 right),
432 old stress stories,432 new drop stories, every intermediate state/answer and
216 pairs/suite. Canonical long stories10/25/100, release-stays/repickup/cycles and
renaming. Local rules exhaustively trained; sequence composition, not novel-rule
or natural-language generalization. Tool and demo show key stays after Maya drops
and leaves, then follows Leo after pickup. No simulator in inference.

Runs `drop-tracker-20260925T152234Z-960fa3` / `...152306Z-abb074`; smoke
`...152207Z-03554f`. Initial smoke `...152128Z-ec8333` failed before training due to
missing snapshot experiment.json; fixed packaging, retained failure. Generator
rejected duplicate short stories before scoring; deterministic resampling ensures
unique stories. User deferred prediction; none attributed to them.

130 tests pass; frozen-parent reproduction, initialization preservation, full
reload/independent inference replay, source/data hashes, simulator labels and
optimizer/batch counts verified. CPU-only training. No final-test/GPT/20M changes,
active jobs, commits or publication. [Results](DROP_TRACKING.md),
[record](records/drop-tracker-result.json), [demo](records/drop-demo.json).
Next proposal: separately scoped two-object extension with non-interference tests;
not queued. All changes local/uncommitted; ignored weights not Git-backed.

## September 25, 2026 — shared frozen tracking through four objects

User requested two/three/four-object support and tests. Added explicit per-object
predicted memories and deterministic routing around the unchanged626-parameter
drop tracker. Moves broadcast, object events target one memory. This is engineered
system capacity with learned local rules, not new joint-model learning; zero updates.

Both seeds pass576 new stories (192 per object count), all36,000 event states and
all object answers;288 complete pairs. Preserve all864 existing one-object stories
exactly.28,216 non-interference checks,1,152 projections/57,892 event comparisons,
288 rename pairs/18,000 event comparisons pass. Related checks not independent samples.
Run `multi-objects-20260925T155024Z-c4278e`.134 tests pass; full inference and simulator
replay, regeneration and source/output/parent hashes verified. CLI/example added;
old CLI/checkpoints unchanged. No training, final-test/GPT/20M changes, active jobs,
commits or publication. [Results](MULTI_OBJECT_TRACKING.md),
[record](records/multi-object-result.json), [demo](records/four-object-demo.json).
Next possible task: separate semantic illegal-event validation contract; not queued.


## September 25, 2026 — matched20M corpus pilot

User accepted returning to the larger model; predicted clear story and answer gains.
Reviewed12 deterministically selected training stories under a declared policy;
retained noisy immutable pack without selectively repairing validation. Candidate
regeneration/tokenizer/hash checks passed. Added fixed-token snapshot runner and
independent replay reporter;138 tests pass. Initial smoke failed before updates
because original optimizer needed module device_type; adapter fixed and corrected
smoke passed. All snapshots preserved.

Completed `language-comparison-20260925T160315Z-103d8a`: four fresh19,661,000-parameter
models, paired seeds42/43, old versus curated data,256 updates/2,097,152 tokens each.
Old exact arithmetic/tracking0%; curated arithmetic5/38 and10/38, tracking163/240
and221/240, both-correct pairs45/120 and101/120. Candidate NLL improves58.3%/58.7%,
but old-domain NLL worsens123.2%/126.1%. Arm-label-hidden story rubric improves but
all completions remain weak in coherence. Promising scoped improvement, neither
reliable nor a general replacement. This is not a comparison with the historical
longer-trained20M checkpoint.

Verified92 hashes, paired initialization, optimizer steps and budgets. Reloaded all
four checkpoints and reproduced1,352 answers,16 stories and28 common-stream losses.
Sampled driver5.287GB/tensors0.189GB; no memory failure; cleanup sample retains live
references before worker exit, so no zero-memory/continuous-peak claim. Full-record
normalized overlap audit0/467 candidate validation versus32,862 old training; no
claim of semantic arithmetic novelty across all old data.

[Full evidence and limits](LANGUAGE_COMPARISON.md). Proposed next experiment is
answer-focused fine-tuning against matched full-text continuation; not queued.
Final specialist test unopened, old snapshots intact, all jobs exited. Local and
uncommitted; ignored data/checkpoints are not Git-backed.


## September 25, 2026 — answer-focused20M fine-tuning rejected overall

User authorized the prior recommendation. Declared128 extra updates/1,048,576
input tokens per branch, both curated parent seeds, identical token order and
fresh matching optimizer states with lower LR. Full cross-entropy versus60/20/20
normalized story/arithmetic-answer/tracking-answer losses. Added metadata packing
without changing tokens; gradient, boundary, missing-domain and full-loss tests.
Both-objective smoke `answer-focus-20260925T163037Z-6ec662` passed. No prediction
received before scoring; no extra trials or dataset changes after scores.

Completed `answer-focus-20260925T163114Z-bc593a`. Parent/full/focus primary arithmetic
42:5/4/3 of38;43:10/5/3. Tracking42:163/204/222 of240;43:221/221/223. Both-correct
pairs42:45/87/102;43:101/102/103 of120. Focus story loss slightly better than full
but7.57%/7.18% worse than parents; both methods fail parent retention. Focus passes
tracking only, fails arithmetic, story and reliability gates. Reject overall upgrade;
retain scoped tracking evidence and original curated baselines. Story samples remain
weak; subjective rubric not used to override failed objective gates.

143 tests pass;96 hashes verified. Replayed all1,352 answers,16 stories and28 losses.
Rebuilt both128-step streams and masks, verified token equality, supervision counts,
parent fingerprints,128 fresh optimizer steps/384 total steps. Focus supervised
681,239/681,249 positions vs full1,048,576 with normalized domain weights. Runtime
61.82/71.67/62.12/67.19 seconds (full42/focus42/full43/focus43). Driver sampled max
5.2875GB; live tensor max0.189GB; GC/reference cleanup returns live tensors to0,
driver~0.54GB before worker exit. Not continuous peak measurement.

[Protocol and records](ANSWER_FOCUS.md). Next proposed task is frozen training-set
arithmetic audit versus held-out cases before new training. No jobs remain, original
final test unopened, snapshots intact. Local/uncommitted, weights/data ignored and
not Git-backed. No commits/pushes or changes to tiny/3M specialist weights.


## September 25, 2026 — broader story data improves loss, fails story-quality gate

User authorized the broader-data recommendation with unchanged19.66M architecture.
Built50,000-story training/2,000-story validation pack from64 evenly spaced1MiB
windows of pinned TinyStories GPT4 source; byte ranges verified, exact/near overlap
filtered against the original1,200 stories.11,586,717/462,341 stored tokens. Full
selection/token regeneration and136 file checks;20-story editorial review retains
minor/noisy fiction defects under a predeclared policy. Not a clean factual corpus.

Completed `story-scale-20260925T165227Z-84d6fa`: four fresh story-only models,
small/large × seeds42/43,1,024 updates/8,388,608 tokens each. Same architecture,
optimizer, schedule, tokenizer and paired initial weights; corpus count, coverage
and filtering vary together. No QA supervision, not warm starts or skill retention.
At2.1M→8.4M exposure, new-story loss small42 3.4363→4.5618, large42 1.9975→1.5009;
small43 3.4343→4.5832, large43 2.0296→1.5135. Broader data reduces final held-out
loss67.10%/66.98%; longer control training overfits both seeds. New loss stream
65,536 targets, not the whole2,000-story validation pool.

All32 final samples rated with arm/seed labels hidden before key reveal. Larger
models improve grammar/coherence but worsen repetition. Means G/C/N out of2:
small42 .125/0/1.375; large42 2/.625/.875; small43 .5/0/1.25; large43 1.75/.375/.5.
Both fail full gate through nonrepetition; seed43 also fails .5 coherence gain.
Fully coherent large samples1/8 and0/8: neither meets6/8 milestone. Retain measured
language-modeling improvement, reject reliable storyteller/overall replacement claim.
All arithmetic/tracking exact scores0; those tasks were not trained here.

147 tests passed;216 run/source/input/output hashes verified. Rebuilt training
streams, checked optimizer steps/initial weights/budgets; all8 checkpoints reproduce
2,704 QA outputs,64 stories and32 losses. Two-update smoke passed. Sampled driver
max5.432GB, tensors0.189GB; post-cleanup0 live tensors/0.625GB driver. Training
494.99/511.46/531.60/496.82 seconds excluding evaluation. Not true peak readings.
[Protocol/artifacts](STORY_SCALE.md). No user prediction arrived before full launch.

Next proposal: frozen greedy-versus-nucleus-decoding comparison with fresh prompts,
both seeds, fixed sampling seeds and all samples reported. Inference-only; no claim
of additional learning. This tests a source of repetition before targeted training;
not automatically queued. Original final test unopened; tiny/3M weights unchanged.
All processes exited, snapshots intact. Local/uncommitted; ignored data/weights
need separate backup. No commits/pushes or automatic training extensions.


## September 25, 2026 — frozen nucleus decoding rejected as quality regression

User authorized fixed greedy vs top-p.9/temperature1 comparison on eight fresh
prompts, both frozen large-corpus seeds, random seeds101/202/303; all64 outputs.
Prediction: less repetition but remaining logic errors. No training/weight changes.
First run174232Z-92bd3b failed before sampling on MPS→float64 conversion; retained.
Moved logits to CPU before float64, added MPS test, reran unchanged configuration.
Completed `story-decoding-20260925T174340Z-49e707`; single-reviewer ratings saved
with model/decoder/random-seed key unopened. All samples disclosed, no selection.

Mean repeated4-grams seed42 8.576%→.404%,43 4.244%→.087%. Grammar2→1.292/1.042;
coherence .625→.042 / .250→.083; premise .625→.250 / .250→.167. All outputs96 tokens,
none empty. Both models fail grammar/coherence/premise retention;0/16 greedy and
0/48 sampled reach full joint rubric. Reject sampling default, not every possible
decoder. Seed43 absolute5-point repetition threshold impossible at its low baseline;
recorded fixed-gate limitation, with independent quality failures supporting rejection.

153 tests pass.216 parent and64 replay hashes verified; all64 token sequences/texts/
stop reasons reproduce. Weight fingerprints unchanged. Zero exact normalized prompt
substring matches across53,200 stories; semantic novelty not guaranteed. Generation
41.39s/replay40.15s. Phase-sampled driver6.576GB/tensors.0776GB; released0 live tensors.
[Protocol and evidence](STORY_DECODING.md). All jobs exited, no commits/pushes or
specialist final-test access; prior snapshots and datasets unchanged.

Next proposal: fixed additional8.4M-token training block for both broader-data parents,
same corpus/architecture, predeclared continuation schedule/checkpoints/quality gates.
Prior large-corpus held-out loss kept falling, and8.4M exposure is less than one
11.6M-token corpus pass. Undertraining hypothesis, not guaranteed remedy; this next
experiment would change weights. Not started; no automatic decoding/training sweep.


## September25,2026 — actual broader-story continuation gives mixed behavioral gains

User authorized training and asked whether this was merely checkpoint checking.
Ran `story-continuation-20260925T175635Z-8fc214`: restored both19.66M larger-corpus
parents AND optimizer/RNG state, rebuilt/verified original stream, continued next
batch.1,024 new updates/8.4M tokens per seed,16.8M total; same corpus/architecture.
Defined LR restart .05→.25→.05 base, Muon momentum.95/decay.005→0. No fresh optimizer
or data restart. Smoke175552Z-e1fc16 verified exact state,1026 counters and changed
weights.155 tests pass. User predicted clear gains in consistent stories.

Common new-story NLL parent/mid/final42:1.500870/1.467398/1.414442;43:1.513487/
1.478039/1.427143.5.76%/5.70% final reductions pass loss gate. All64 parent/final
stories rated with labels hidden: coherence42 .625→.250,43 .3125→.625; grammar42
2→1.9375,43 1.875 unchanged; premise42 .4375→.375,43 .3125→.4375. Repeated4-grams
42 7.061%→7.095%,43 9.994%→5.880%. Full joint rubric42 1→0/16,43 0→1/16. Seed43
passes useful-improvement gate; seed42 fails, hence overall two-seed FAIL. Neither
reliable. Prediction not supported across seeds; preserve all evidence, no cherry
picking or automatic parent replacement. QA remains0; this phase did not train QA.

212 independent provenance hashes verified; full2,048-step streams rebuilt, restored
optimizer fingerprints and1536/2048 counters checked. Four saved new checkpoints
replay1,352 QA outputs/64 stories/16 losses; parent reproduction before training
adds676 QA/32 stories/8 losses. Both models saw all50,000 stories. Training523.33/
510.52s. Phase-sampled driver5.437GB/tensors.1795GB, released0 tensors; not true peaks.
[Protocol/artifacts](STORY_CONTINUATION.md). Prior development prompts and one reviewer
limit the story assessment. Original final test unopened; no active jobs, all local
and uncommitted. Data/weights remain ignored and need separate backup.

Next proposed task: checked short-continuation curriculum for preserving actors,
objects and goals, using legal simulator trajectories plus reviewed prose, broad-
story rehearsal and fixed held-out/retention gates. Not started, not guaranteed;
no automatic generic continuation or decoder sweep. Both8.4M parents kept as baselines.


## September 25, 2026 — embedding precision pilot

User authorized BF16 rounding measurement and a matched FP32 comparison. Four
branches received 128 actual training updates each. First-update unchanged/shadow-
changing fractions: BF16 88.38%/87.35%, FP32 0%/0%. Tiny final NLL advantages
(.021%/.015%) did not translate into consistent story gains: coherence improved
slightly for seed42 and fell for seed43. Predeclared both-seed adoption gate fails;
no defaults changed. All64 stories reviewed with labels hidden. [Full results](EMBEDDING_PRECISION.md).

158 tests;229 hashes; four aggregate first-update audits,16 losses and64 final
stories reproduced. Both FP32 full first-update model hashes failed replay, also
in a fresh seed42 process; this unresolved limitation is explicit. Final checkpoint
fingerprints and inference verified. Next task is a bounded per-tensor reproducer,
not another long training run. No commits/pushes; ignored weights/data local only.


## September 25, 2026 — checked short-continuation training

User explicitly deferred precision investigation. Built3,072 authored legal
continuations and192 paired held-out combination/arrangement cases, all simulator-
checked with illegal/goal-failing alternatives. Actual four-arm BF16 fine-tuning
completed: control versus mixed focused curriculum, seeds42/43,128 updates each.
[Results and samples](SHORT_CONTINUATIONS.md), run190214Z-9459f2.

Both targeted models reached100% contrastive all-correct on96 new combinations;
rearranged75.0%/81.3%. Free short generation4/4 canonical prompts correct each but
0/4 and1/4 rearranged, with explicit actor/prerequisite errors. Broader NLL retention
passes2% tolerance; broader generated-quality gates fail overall. Keep scoped
learning evidence without replacing models or claiming generality. All144 samples
rated label-hidden before key; parent ratings subjective and rescored this phase.

163 tests;227 hashes; six checkpoint evaluations reproduce144 generations,12 broad
losses and5,376 candidate scores. All data/streams/masks regenerated, counters and
shared rows checked. Smoke caught NumPy input/target aliasing; fixed with copies
and regression test, failed snapshot retained. No active jobs, commits or pushes;
ignored data/weights local only. Next proposed v2 counterbalances order and freezes
fresh checks; no extra training queued. Precision remains deferred.


## September 25, 2026 — larger prose corpus and size comparison

Expanded prose-only TinyStories pool to 200,000 records / 46,391,917 tokens from
256 MiB of verified pinned-source windows. Trained fresh 8.06M and 19.66M models,
two seeds each, 4,096 updates / 33,554,432 tokens per model. [Full results](PROSE_SCALE.md).
Final story NLL small 1.3828/1.3863, large 1.2797/1.2807. Small saves 39–46% training
time but fails closeness. Neither passes story-quality requirements: only 1/32
fresh stories per size has full coherence and premise. Preserve actual learning
and resource results without claiming useful story reasoning or changing defaults.

166 tests; full data regeneration; 358 hashes, 34 live source checks, all paired
streams and eight saved checkpoints verified. Sixteen losses and 96 strings
reproduce; all stories rated label-hidden before key. Independent BOS-only decoding
confirms legacy control-byte stop condition had no effect here. No Metal failures.
Limited by one reviewer, small/reused development sets, short greedy outputs,
less than one corpus pass and context/recipe differences versus history.
Next proposal: published TinyStories checkpoint reference evaluation before more
from-scratch training. No jobs remain; all local/uncommitted and weights ignored.


## September 25, 2026 — published TinyStories reference evaluation

Completed `tinystories-reference-20260925T235112Z-973717`; no training. [Results](TINYSTORIES_REFERENCE.md).
Pinned TinyStories-8M is actually 19.70M unique parameters. On the same 24 prompts,
fresh full C+P3/16 versus0–1/16 in our models, old5/8. Reference fresh coherence
.8125/premise1.125/repetition4.17%; fixed usefulness gate still fails. Sixty-word
sensitivity scores unchanged. This is one unblinded reviewer and different training
provenance; no causal or universal capability claim.

All24 cached/no-cache token sequences agree, weight hashes unchanged,16 legacy
buffers verified, pinned files hashed. Initial strict-load failure preserved;
verified tied-output alias fixed loading. No custom model, dependency lock or default
changes. Proposed checked-continuation pilot remains unstarted. No active jobs;
local/uncommitted, downloaded weights ignored and not Git-backed.


## September 25, 2026 — larger published reference

[Results](TINYSTORIES_LARGER_REFERENCE.md), run `tinystories-larger-reference-20260926T000023Z-1288d6`.
TinyStories-28M is51.99M unique loaded parameters. On the same24 prompts, newer
full C+P6/16 vs3/16, older4/8 vs5/8. Passes fixed newer-prompt improvement rule,
fails absolute reliability. Overall coherence falls1.0417→1.0000; mixed result,
not uniform progress. Short60-word excerpts7/16 vs3/16; all primary outputs kept.

All24 cached/no-cache token sequences reproduce; unchanged weight hashes;16 legacy
buffers verified; all five tokenizer files identical to previous reference. No
training/default/dependency-lock changes, failures or queued jobs. Single unblinded
reviewer, development prompts and unknown publisher training limit interpretation.
Next proposed bounded targeted fine-tuning pilot remains unstarted. Local/uncommitted.


## September 25, 2026 — SmolLM2 local reference and architecture

User requested a better-reviewed larger HF model that comfortably runs locally.
Selected SmolLM2-1.7B-Instruct after source review; actual1.711B parameters. Completed
`smollm2-reference-20260926T001417Z-0116e7`; [results/architecture](SMOLLM2_REFERENCE.md).
Newer11/16 full C+P vs52M6/16, older5/8 vs4/8; reliability12/16 still fails. User's
most-stories prediction supported on this small sample, not general reliability.
Very short outputs and3 prompt restatements limit usefulness. Native chat interface,
precision, model size and publisher training differ; no architecture-only conclusion.

Measured17tok/s, sampled4.893GiB driver,3.539GiB peak RSS, no swap growth on16GiB M2 Pro.
24 cached replays exact, weights unchanged,3/882 no-cache audit argmax differences.
Initial metadata JSON-set failure preserved externally because handler left stale
running status; no process remains. No local training/default/lock changes. Proposed
next task is fresh counterfactual tracking evaluation, not another model-size sweep.
All local/uncommitted; weights ignored and need separate backup.

## September 25, 2026 — Fresh SmolLM2 counterfactual tracking

## Completed fresh tracking probe

Run `smollm2-tracking-20260926T002646Z-9476f7` completed; no training. Strict two-field answers **0/16**,
paired success **0/8**; both provisional answer thresholds fail. Manual secondary
inspection finds correct stated room in **7/16** (five compass, two lantern cases),
but omitted or incorrect holder information prevents any complete correct answer.
Six lantern answers literally say `room | nobody`: format/template copying is a
material confound, not proof that all underlying location knowledge is absent.
All eight recipient/object-identity cases fail strict answers; transfer cases also
produce wrong-location continuations, showing failures beyond output formatting.

Strict continuation pass **2/16**, below14/16. Passing cases retrieve the lantern
at Tomas's current location and use it to light the way. Several other outputs
have correct source locations but omit the explicit travel or co-location required
by this task; these are not all impossible narratives under a looser literary rubric.
Six cases retrieve an object from the wrong place after a transfer; another retrieves
an already-carried lantern from its former room. Ratings are one unblinded review,
not an independent assessment. Different task/instructions mean these scores must
not be interpreted as regression from the earlier11/16 continuation score.

An independent event-grammar checker verified all16 labels and legal transitions;
all8 pairs require different answers.32/32 cached replays match; no-cache argmax
mismatches **0** in this run. Parameter hashes unchanged. Median generation
15.51 tokens/s; sampled driver maximum
4.870GiB. System swap unchanged. No Metal error.

[All prompts, outputs and review reasons](SMOLLM2_TRACKING_SAMPLES.md),
[case pack](records/smollm2-tracking-cases.json),
[result](records/smollm2-tracking-result.json),
[review](records/smollm2-tracking-review.json),
[decision](records/smollm2-tracking-decision.json).

## Next recommendation

A bounded LoRA feasibility/pilot plan is now justified by identified errors, not
by assumed fluency. First measure a short training-step memory smoke and ensure
separate natural-language location/holder scoring distinguishes output-format
learning from state tracking. Then compare an unchanged parent with adapters trained
on disjoint checked transfer/drop/pickup examples, retaining broad-story checks.
Keep these16 stories evaluation-only; create separate unseen pairs before training
and never optimize their exact sentences. No LoRA package installation, training,
fine-tuned weights or automatic next run has occurred. Local fit and gains are not
yet established. Full fine-tuning is possible in principle but not the proposed
16GiB starting point; adapters change the effective model while preserving the parent.

## September 25, 2026 — First SmolLM2 LoRA pilot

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

## September 25, 2026 — SmolLM2 LoRA second-seed confirmation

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

## September 25, 2026 — Balanced LoRA mix comparison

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

## September25,2026 — Three serial steps: diagnose, continue, verify

## Completed three steps, in order

All three steps completed. **Keep both160-update adapters as stronger tracking
candidates for this bounded task.** They pass the frozen continuation/retention
gates, with a small observed story-quality cost. No general model default changes.

### 1. Diagnose learning

Frozen revised80 adapters were tested on every128 training question and64 existing
development question, with greedy answers and target-only loss. Model fingerprints
unchanged; all development token sequences match earlier saved outputs exactly.

| Diagnostic | Seed42 | Seed43 |
| --- | --- | --- |
| All training answers |98/128|105/128|
| Original-pattern training |55/64|58/64|
| New-contrast training |43/64|47/64|
| New-contrast development |20/32|25/32|
| New-contrast training token NLL |0.2672|0.1847|
| New-contrast development token NLL |0.4120|0.3003|

Both fail the90% training-fit threshold. Both get only8/16 two-object re-drop
training answers right. This establishes incomplete fit; it does not isolate its
cause or prove extra updates will always generalize. Loss includes EOS and is not
an accuracy score. Full breakdowns by event and question field are saved.

### 2. Apply one bounded response

Each revised adapter receives exactly80 more updates on unchanged data and training
hyperparameters, reaching160 cumulative. Fresh optimizer/RNG/data-order state is
explicitly restarted; old runs lack optimizer state. These are weight continuations,
not exact resumed training or matched uninterrupted160-step runs. No data revision,
learning-rate tuning or checkpoint selection during training. No confirmation
inference until both continuations finish.

Seed42 `smollm2-lora-extend-seed42-pilot-20260926T013831Z-1ef19d` completed116.22seconds;
seed43 `smollm2-lora-extend-seed43-pilot-20260926T014109Z-094e30` completed117.96seconds.
Both update1,572,864 adapters and preserve all1,711,376,384 original parameters.
Serialized tensors exactly match memory. Peak sampled training driver5.128GiB;
process peakRSS3.694/3.699GiB(overlap, do not add). Finite losses/gradients throughout.

### 3. Verify before accepting

Fresh confirmation32 stories/64 questions was frozen before continuation, with
no exact overlap with any previous training/development stories. Same families and
wording, new combinations; half shared/half unseen entity vocabulary. All labels
replayed independently. Matched original/revised/continued adapters evaluated on
identical prompts. Each saved continued adapter is loaded from disk, with fingerprints
unchanged through evaluation. Original specialist final test remains unopened.

| Same fresh confirmation | Original42 | Revised80/42 | Continued160/42 | Original43 | Revised80/43 | Continued160/43 |
| --- | --- | --- | --- | --- | --- | --- |
| All correct answers |49/64|44/64|61/64|51/64|53/64|62/64|
| All complete pairs |6/16|2/16|14/16|5/16|8/16|14/16|
| Original-pattern answers |30/32|26/32|32/32|29/32|31/32|32/32|
| Targeted answers |19/32|18/32|29/32|22/32|22/32|30/32|
| Targeted complete pairs |0/8|0/8|6/8|0/8|1/8|6/8|

Every predeclared tracking gate passes for both seeds: >=4 additional targeted
answers, >=2 additional targeted pairs, preserved original-pattern scores and at
least matched original-adapter total. Do not compare this new set directly with
previous development scores. No seed is discarded. All remaining confirmation
errors are on two-object re-drop cases, so tracking is not universally reliable.

Targeted training fit rises43→60/64 and47→63/64. Target token NLL0.2672→0.2167
and0.1847→0.0125; a few confident mistakes can keep loss high despite more correct
answers. The gains support additional exposure as useful for this recipe, without
proving training duration was the sole cause of previous weakness.

**Story retention has a cost:** full coherence+premise6→5/8 for both seeds. This is
within the predeclared one-case tolerance, not absence of regression. Seed42
G2/C1.875/P1.75 versus2/1.875/1.875 before; seed43 G2/C1.625/P1.75 versus2/1.75/2.
Both pass mean-score tolerances. Some outputs become brief and underdevelop their
goals; injured-bird and promise-repetition issues remain. One unblinded reviewer,
eight prompts, familiar event templates and two seeds limit generalization claims.

Diagnostic run `smollm2-fit-20260926T013336Z` took197.03seconds; confirmation run
`smollm2-confirm-20260926T014320Z` took242.69seconds. Resource caps respected. Highest
sampled driver across the three steps5.239GiB; no excessive swap growth. Before/after
model hashes match for all diagnostic/evaluation passes; training base hashes match,
adapters change. All prior records/scorer/data hashes preserved; no lock changes,
commits/pushes, active jobs, hidden extra training or model-default replacement.

[Diagnostic summary](records/smollm2-fit-summary.json),
[full diagnostic outputs](records/smollm2-fit-outputs.json),
[final decision](records/smollm2-continuation-decision.json),
[all confirmation samples](SMOLLM2_CONTINUATION_SAMPLES.md),
[portable confirmation outputs](records/smollm2-continuation-outputs.json),
[verification metadata](records/smollm2-continuation-verification.json),
[seed42 continuation](records/smollm2-lora-extend-seed42-pilot.json),
[seed43 continuation](records/smollm2-lora-extend-seed43-pilot.json).
Each training run has a6.3MB `adapter/adapter_model.safetensors`; local/ignored,
requires backup and the pinned parent. Old and revised80 checkpoints remain intact.

## Next concrete task

Freeze both continued adapters and test longer mixed-event chains with more
interleaved objects before further training. This probes whether the learned
rules compose beyond these short familiar templates. Keep the observed story
tradeoff visible; do not call these generally improved language models. No such
new test or further training is started by this closeout.

## September 25, 2026: frozen tracking stress checks

## Results: all three checks completed serially

Both frozen 160-update adapters were evaluated; weights did not change. Simulator
labels were independently checked against the rendered stories. Scores below are
correct answers, with location and holder asked separately.

| Check | Seed 42 | Seed 43 |
| --- | --- | --- |
| Original order → reordered | 14 → 14 /16 | 16 → 15 /16 |
| 4 → 8 → 16 events | 14 → 13 → 11 /16 | 16 → 14 → 15 /16 |
| Single-active, primary object | 8/16 | 12/16 |
| Two grouped, primary object | 8/16 | 10/16 |
| Two interleaved, primary object | 9/16 | 12/16 |
| Single-active, both objects | 10/32 | 13/32 |
| Two grouped, both objects | 18/32 | 22/32 |
| Two interleaved, both objects | 16/32 | 22/32 |
| Interleaved stories with all four answers correct | 0/8 | 1/8 |

Order totals hide changed errors: seed42 lost two correct answers and fixed two;
seed43 lost one. Four-event outputs replayed exactly across the first two stages.
Seed42's 16-event score crosses the predeclared three-answer net-drop flag; seed43
is neither uniformly worse nor monotonically worse with length. No object-stage
primary net drop crosses that flag, but absolute accuracy and whole-world errors
clearly preclude a reliability claim. Interleaving is not consistently worse.

A posthoc coverage audit found that all 64 training stories in BOTH original and
revised packs query the first-listed object. Secondary-only scores are 2,10,7 /16
for seed42 and 1,12,10 /16 for seed43 (single/grouped/interleaved). This is a concrete
coverage gap, not proof of one causal shortcut. Primary-object failures already
show a separate composition weakness. The single-active control is weak too;
therefore these results cannot attribute all failures to tracking two active objects.
Each condition contains only eight scenario groups; answers within a group correlate.
Earlier 61/64 and 62/64 confirmation scores remain valid on their narrower set.

All 352 generated answers used the unchanged scorer and checked labels. All three
runs completed within caps; maximum sampled driver memory 4.299 GiB, no swap growth.
Full-model fingerprints match before/after each seed. No training or broad-story
retention rerun; parent, adapters, earlier evidence and original final test preserved.

Evidence: [order decision](records/smollm2-stress-order-decision.json),
[length decision](records/smollm2-stress-length-decision.json),
[objects decision](records/smollm2-stress-objects-decision.json),
[coverage/resources audit](records/smollm2-stress-coverage-audit.json).
Raw outputs and token IDs: [order](records/smollm2-stress-order.json),
[length](records/smollm2-stress-length.json), [objects](records/smollm2-stress-objects.json).
Readable samples: [order](SMOLLM2_STRESS_ORDER_SAMPLES.md),
[length](SMOLLM2_STRESS_LENGTH_SAMPLES.md), [objects](SMOLLM2_STRESS_OBJECTS_SAMPLES.md).
Frozen pack: [data](records/smollm2-stress-data.json). Run IDs and resource measurements
are in the audit; each run retains its original protocol/source/data snapshots.

## Next proposed training experiment

Test balanced query roles first: keep the existing training stories and architecture,
label both objects using the simulator, and compare first-only versus balanced-object
question sampling under matched updates and seeds. Preserve original candidates.
Freeze fresh story-group-held-out evaluation before training, score each object slot
and both fields, and check familiar tracking and broader-story retention. Record
exposure differences. Existing stress cases are now development diagnostics, not a
fresh confirmation set. Only change event composition in a separate later experiment
if this fails to address the primary-object weakness. No new training is queued.

## September 26, 2026: balanced query training and small architecture

## Completed results

All four80-update training branches completed from their matched160-update starting
adapters (240 cumulative). Base weights unchanged; adapter weights changed and
serialized tensors verified. Fresh-process evaluation loaded all six saved models,
including starting controls. Both seeds pass every predeclared gate. Adopt balanced
query-role adapters as the tracking candidates; preserve earlier checkpoints and
avoid any global language-model replacement claim.

| Seed / arm | First object /64 | Second object /64 | Total /128 | Complete worlds /32 | Interleaved answers /32 | Interleaved worlds /8 |
| --- | --- | --- | --- | --- | --- | --- |
| 42 / starting | 59 | 26 | 85 | 8 | 18 | 0 |
| 42 / first | 60 | 26 | 86 | 7 | 22 | 0 |
| 42 / balanced | 63 | 55 | 118 | 23 | 28 | 4 |
| 43 / starting | 61 | 25 | 86 | 9 | 23 | 1 |
| 43 / first | 61 | 29 | 90 | 11 | 24 | 1 |
| 43 / balanced | 59 | 55 | 114 | 22 | 22 | 2 |

Balanced second-object gains versus equal-update controls:29/64 and26/64. First
object changes:+3/64 and−2/64. The latter is a real small decline, within tolerance.
Composition answers improve22→28/32 for seed42 but decline24→22/32 for seed43,
exactly the allowed two-answer tolerance. No claim of consistently improved complex
tracking. Complete-world scores show that substantial errors remain.

Fixed training-fit subset: balanced64/64 and61/64, versus control45/64 and49/64.
This64-question subset covers drop_order,object_identity,own_revisit,new_retriever;
it is not an exhaustive fit audit or a test of all difficult training categories.
Do not infer perfect training fit overall. Fresh evaluation uses32 story variants
in16 paired scenario groups; questions/variants correlate, and templates are familiar.
The composition set has only8 independent groups. This is evidence of query-role
learning, not broad natural-language generalization or universal tracking ability.

Eight-story unblinded retention review: starting full coherence+premise5/8 for both;
balanced6/8 for both. Seed42 mean coherence1.875→1.750 is a real decline; means
remain within the frozen tolerance. Single-reviewer small-set scores are limited.
Exact duplicate prompt/completion strings inherit identical ratings. No generated
teacher data or evaluation answers were fed into these training runs.

Paired training story/task order and starting adapter hashes verified. Per-arm input
exposure18,012–18,064 tokens,with total exposure difference<0.05% within each seed;
target-token counts differ429→421 and423→419. Balanced arm halves first-role
presentations to80 and adds80 second-role presentations; answer distributions
necessarily change. Four pilots took~114–115seconds each; maximum sampled Metal
driver5.230GiB,zero swap growth. One process/model at a time; no allocator override.
Evaluation1392 outputs =1344 tracking/fit answers plus48 story continuations,
~515seconds; weights unchanged throughout evaluation.

Evidence: [decision](records/smollm2-query-decision.json),
[training audit and run IDs](records/smollm2-query-training-audit.json),
[raw evaluation](records/smollm2-query-evaluation.json),
[all samples](SMOLLM2_QUERY_SAMPLES.md),
[retention ratings](records/smollm2-query-retention-review.json),
[frozen data](records/smollm2-query-balance-data.json),
[support-source snapshot](records/smollm2-query-source-support.json).
All local/uncommitted; parent and adapters remain ignored and require separate backup.

Next: the user also requested a small model borrowing SmolLM2's architecture.
Its [19.67M prototype and training smoke](SMOLLM2_STYLE_SMALL.md) are separate.
A matched small-model architecture comparison on the existing prose corpus is the
next proposed substantive training experiment. Keep tracking improvements intact;
architecture smoke does not establish better writing. No further training queued.

## Completed feasibility result

Run `smollm2-style-smoke-20260926T084950Z` completed16 updates/16,384 training tokens in
4.18 measured model-work seconds (excludes input verification/setup).
All19,666,560 parameters trainable inFP32. Fixed held-out4096-token NLL decreased
9.0823→6.8703; this is an early learning signal,
not a useful prose-quality result or a controlled comparison against the old model.
Weights changed, gradients finite, tied embeddings checked, saved checkpoint reloaded
with matching fingerprint. Maximum sampled driver1.197GiB; no swap growth. Source,
configuration, corpus hashes, input-stream hash and serialized model hash recorded.

[Smoke evidence](records/smollm2-style-smoke.json),
[configuration](../experiments/smollm2-style-20m.json),
[runner](../scripts/smoke_smollm2_style.py). Saved weights under the run's `model/`
are local/ignored. No existing checkpoint modified; no teacher-generated data used.
The architecture-vs-distillation clarification was unanswered during this run;
only the common architecture feasibility step was executed.

Next proposed experiment: freshly initialize both~20M architectures, match tokenizer,
prose data stream,token exposure,context,precision and optimizer recipe, and compare
held-out loss plus reviewed story consistency across two seeds. This is a whole-
architecture comparison. Teacher-data training is a separate later factor, not
implicitly included. No full corpus training or large download queued.

## September26,2026: practical small pretrained model training launched

## Current task: pretrained360M SFT training is running

User authorized choosing and starting the practical pretrained small-model path,
superseding the proposed from-scratch20M comparison. [Protocol](SMALL_PRETRAINED_SFT.md).
SmolLM2-360M-Instruct pinned `a10cc1512eabd3dde888204e902eca88bddb4951`,download
verified.2,816 training examples:1,024 natural story continuations,256 checked
state summaries,1,024 tracking QAs,512 exact-answer instructions. Development192
examples; final192 exact-answer tasks plus16 story prompts. Story opening overlap
fixed before training; explicit wagon/ball contradiction excluded after12-example
editorial spot check. Natural prose is not exhaustively logic-verified.

4-update smoke passed; actual1,200-update run `small-sft-pilot-20260926T093004Z` running.
Last verified step200; do not infer live status from this snapshot. LoRA1,638,400
FP32 trainables,FP16 frozen base,2 microexamples/update,40/40/20 sampling. Save600
and1200,select by development loss,then evaluate unchanged parent vs selected adapter.
[Launch record](records/small-sft-launch.json) has process IDs and logs. Inspect
`runs/small-sft-pilot-20260926T093004Z/losses.json` for progress and
`docs/records/small-sft-pilot.json` for completed/failed status. A bounded completion
monitor is already running; it launches `eval_small_sft.py` and `report_small_sft.py`
only after successful training. DO NOT launch a duplicate training/evaluation job.

Next concrete task: inspect completion records; if completed,review32 parent/adapter
story outputs,write run-matching `small-sft-story-review.json` with the frozen rubric,
rerun reporter and explain both relative gains and remaining absolute limitations.
Automatic reporter leaves review pending; no promotion claim until reviewed. If a
resource/numerical cap stops the job,inspect failure rather than silently restart.
Original specialist final test untouched; prior models preserved. No RL,commits or
pushes. Ignored parent/checkpoints require separate backup. The CLI
`scripts/ask_small_sft.py` will load the selected completed checkpoint when available.


## September26,2026: memory and precision recovery; FP32 run launched

## Current task: FP32 pretrained360M SFT run active

User authorized the practical pretrained small-model training path. Current run
`small-sft-fp32-pilot-20260926T114704Z` uses FP32 frozen base and FP32
LoRA1,638,400 trainables,fixed256-token right-padding,ignored padding loss,no explicit
attention mask.1,200 updates,2 microexamples/update,40/40/20 story/tracking/instruction
sampling. Same2,816-example mixture and frozen dev/final sets. [Protocol and recovery
history](SMALL_PRETRAINED_SFT.md), [live-status pointers](records/small-sft-launch.json).
Check live files/processes; this handoff is a snapshot. DO NOT start duplicate GPU jobs.

Initial variable-length FP16 pilot stopped after242 updates when system swap grew
548MiB (>512MiB cap),before a saved600-update checkpoint. Fixed-shape FP16 then
failed validation before training; no-mask FP16 smoke also failed on instruction
padding. A controlled FP32 check resolved this: padded/unpadded losses differ by
<0.000002,valid logits by<0.000170 across three task types. [Diagnostic](records/small-sft-padding-fp32-check.json).
FP32 four-update smoke passed with changed adapters,unchanged base and ~2.8GiB
sampled driver. Historical failed records/source snapshots remain intact.

Current full run saves600/1200,selects by development loss,then the already-running
bounded completion monitor launches FP32 parent/adapter final evaluation and scores
exact-answer tasks. Current scripts: `train_small_sft_fixed.py`,
`finish_small_sft_fixed.py`, `eval_small_sft_fixed.py`, `report_small_sft_fixed.py`.
Current records use `small-sft-fp32-*`; older `small-sft-*`, `small-sft-fixed-*` and
`small-sft-stable-*` contain superseded/failed attempts. Resource caps unchanged;
no further variants/restarts queued. Full-run outcome is NOT known yet.

Next concrete task: read `small-sft-fp32-pilot.json` and completion/evaluation records
when available. If successful,review32 parent/adapter story outputs using the frozen
rubric,write `small-sft-fp32-story-review.json`,rerun reporter,and explain actual
quality/limitations. Automatic report deliberately leaves story review pending.
If the run fails,report the blocker and preserve partial checkpoints without claiming
completion. `ask_small_sft.py` loads the selected FP32 adapter after successful run.
No RL,commits/pushes,original-final-test access or previous-checkpoint replacement.
Ignored weights/data still require separate backup.


## September26,2026: pretrained360M training and review completed

## Completed: useful task gains, story-retention gate failed

The FP32 fixed-shape run completed all1,200 updates in1,147seconds (~19.1min),
followed by256seconds (~4.3min) of final evaluation. Checkpoint1200 was selected by
development loss0.7779 versus0.8386 at600,using no final-set outputs for selection.
Base weights unchanged,adapter weights changed,both checkpoint file hashes verified,
and fresh-process inference fingerprints unchanged. Maximum sampled driver2.735GiB;
system swap decreased16MiB. Earlier FP16/resource failures remain preserved.

| Final metric | Unchanged360M parent | Fine-tuned360M |
| --- | --- | --- |
| Tracking answers | 39/128 | 70/128 |
| Complete tracking worlds | 0/32 | 1/32 |
| Interleaved composition answers | 11/32 | 16/32 |
| Complete interleaved worlds | 0/8 | 0/8 |
| Exact instruction following | 3/32 | 25/32 |
| Stories with full coherence and premise | 6/16 | 4/16 |
| Mean story coherence (0–2) | 1.375 | 1.000 |
| Mean premise preservation (0–2) | 1.6875 | 1.3125 |

Tracking and instruction gates pass; story-retention gate fails because coherence
and premise means each fall. Absolute12/16 story gate also fails. One unblinded
reviewer scored all32 parent/adapter continuations; fantasy and truncation alone
were not errors. Repetition,unexplained object moves and changed goals were errors.
This limited review is not a broad language benchmark. Single seed and familiar
tracking templates also limit generalization claims.

Decision: preserve the adapter as an experimental task-oriented candidate,not an
overall replacement for the parent or the1.7B tracking candidates. It learned more
exact instruction behavior and tracking answers,while prose quality regressed.
Whole-world accuracy remains very low. Lower development story NLL1.6687→1.4702
did not predict better generated stories; checkpoint selection by loss alone missed
this tradeoff. No RL or further training has been started.

Actual exposure:2,400 examples (960 story,960 tracking,480 instruction),293,187 real
input tokens including targets,106,738 supervised answer/EOS tokens,614,400 padded
positions. Story targets contribute~94.4% of supervised tokens despite40% of examples;
each microexample loss was averaged,so token share is not equal loss weighting.
The run did not cover every item in the2,816-example mixture. No full-convergence claim.

[Final decision](records/small-sft-fp32-decision.json),
[all outputs](SMALL_SFT_FP32_SAMPLES.md),
[story review](records/small-sft-fp32-story-review.json),
[training record](records/small-sft-fp32-pilot.json),
[evaluation record](records/small-sft-fp32-evaluation.json).
Training run `small-sft-fp32-pilot-20260926T114704Z`; selected weights in
`adapter-1200/`. Parent and adapter are local/ignored and need separate backup.
No jobs remain running; no commits/pushes; original specialist final test unopened.

Next proposed task: improve the prose targets with reviewed short continuations
that preserve objects and goals while retaining instruction examples,then freeze
fresh evaluation before another bounded run. Do not extend the same mix or add RL
on the assumption that more updates will fix these story errors.

## September 26, 2026 — bounded prose repair stopped after quality gate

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

## September26,2026 — broader prose coverage run launched

User authorized improvements and a longer meaningful run. Expanded reviewed plot
families32→64, reduced mere name duplication to12 variants/plot, retained task pools,
and added full-coverage assertions and optimizer/RNG checkpoint saves every600 updates.
Six-update FP32 smoke passed; same4GiB driver/6GiB RSS/128MiB swap caps. One guarded
2400-update serial pipeline launched, then fresh432-output evaluation and scoring.
This is exploratory broader-data plus exposure, not an isolated causal comparison.
Ten scoring tests passed; no claims of measured improvement yet. See
[protocol](SMALL_PROSE_COVERAGE.md) and [live status](records/small-prose-coverage-pipeline.json).
No automatic retries, promotion, subsequent training, commits or pushes.

Launch verification: six-update smoke passed;10 scoring tests and3 supervisor tests passed. Failure prevents evaluation, duplicate launch is rejected, and successful automatic scoring remains awaiting story review. Launch audit is `docs/records/small-prose-coverage-launch-audit.json`.

## September27,2026 — coverage review complete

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

## September27,2026 — paired-state run launched

User approved teaching fact-sensitive continuations. Built256 training pairs across
supply/location/ownership/tools, checked target plans with a small deterministic
state machine and reviewed8 rendered template branches. Target plan correctness is
not model correctness. Retained512 ordinary story rows and original task pools.
Fresh24 paired checks plus fresh task tests; reused24 prose prompts explicitly for
retention. One2400-update continuation from coverage2400 now running after successful
six-update smoke. A first successful preflight snapshot was preserved before correcting
two grammar issues and rerunning the corrected-data smoke.10 tests pass; same memory
caps,no retries. Serial supervisor will evaluate/score;144-output review remains
required. No measured improvement claimed. [Protocol](SMALL_STATE_PAIRS.md),
[live status](records/small-state-pairs-pipeline.json). No commits/pushes.

## September27,2026 — paired experiment fully evaluated

## September27,2026 — final result: paired objective and prose retention fail

All2400 updates completed in38.32min, then6.37min frozen evaluation. Peak sampled
driver2.735GiB,no swap growth. Every training row seen. Verified4 checkpoints,
528 outputs, source/data/protocol hashes, frozen base, changed adapter and unchanged
inference weights. All144 prose/paired outputs now reviewed; no review remains pending.
Baseline24 prose outputs exactly match the previously reviewed coverage outputs;
ratings reused only after prompt/completion equality verification.

| Check | Starting coverage2400 | New pairs2400 |
|---|---:|---:|
| Tracking answers |117/128|128/128|
| Complete tracking worlds |24/32|32/32|
| Instructions |26/32|26/32|
| Interleaved composition |21/32|29/32|
| Complete composition worlds |0/8|6/8|
| State-correct paired branches |13/48|20/48|
| Both branches correct |4/24|5/24|
| Ordinary prose full coherence+premise |10/24|4/24|

Complete pairs by family: supply0→2/6,location0→2/6,ownership2→1/6,tools2→0/6.
One new-model pair has identical completions and cannot pass. Required16/24 and
+8 complete pairs both fail. Ordinary prose loss6 exceeds allowed2; tracking and
instruction retention pass. Overall experiment fails; do not promote as a prose model.

Review is a single unblinded Codex assessment,not independent/human. Plausible
alternative actions,including self-service and implicit handling,were allowed;
not exact target matching. Each of96 paired branches has a public rationale.
Ordinary prose checks are known retention examples,not new generalization evidence.
Examples of remaining failures: wrong drink recipient, invented Yoko, object retrieved
from bag despite being left beside it, invented ownership, and unallocated second tools.
The ordinary empty-jug story still invents remaining juice; two marbles become four.

Conclusion: substantial measured structured tracking gains do not establish successful
free-text state-sensitive continuation. This recipe failed to transfer reliably and
harmed ordinary prose. Additional exposure/changed mixture may contribute to the
tracking gain; no matched unchanged-data continuation control isolates causality.
Do not claim training improved general reasoning or prose.

Stop this recipe; no new training queued. Preserve checkpoint as a narrow tracking
candidate,keep earlier/default adapters unchanged. No commits/pushes. Original final
test unopened. Before any further training, inspect whether failures already occur
on training-format paired prompts versus held-out wording, using frozen checkpoints
and a bounded diagnostic. This would distinguish a fit problem from transfer failure;
it is proposed only,not another run launched from this failed result.

[Decision](records/small-state-pairs-decision.json),
[all144 generation reviews](records/small-state-pairs-generation-review.json),
[outputs](SMALL_STATE_PAIRS_SAMPLES.md),[closeout](records/small-state-pairs-closeout.json).

## September27,2026 — training-fit diagnostic complete

## Result: strong training fit, poor transfer

Frozen latest checkpoint scored24/24 sampled training pairs (48/48 branches),
versus5/24 held-out pairs (20/48 branches). Every training completion exactly matched
its target. Each family scored6/6 training pairs; held-out scores are2/6 supply,
2/6 location,1/6 ownership,0/6 tools. Gap19 pairs meets the predeclared strong-fit/
poor-transfer interpretation. Same checkpoint and frozen inference verified; no weights
changed. All48 new outputs reviewed, with state-specific rationales.

This is evidence of overfitting to the narrow training distribution. It demonstrates
successful reproduction of the sampled training patterns, not general rule learning
or proof of literal memorization as the mechanism.24 sampled pairs are not all256
training pairs. Held-out wording and entity vocabulary change together, so their
individual effects remain unresolved. Existing held-out results reused with matching
checkpoint and evaluation/review hashes; no final-set re-selection or new training.

Evaluation took64.0s, peak sampled driver1.447GiB,swap growth0.0MiB.
No jobs/reviews remain pending. Repeating the same narrow templates has no demonstrated
justification. Next proposed direction is a tracker-guided writing prototype; if the
research goal is isolating the failure cause, compare wording-only and entity-only
changes while keeping underlying facts fixed. Neither is launched by this diagnostic.

[Decision](records/small-state-fit-decision.json),[review](records/small-state-fit-review.json),
[all outputs and training targets](SMALL_STATE_FIT_SAMPLES.md). No commits/pushes;
default and original final test unchanged.

## September27,2026 — tracker-guided writer prototype completed

## Completed prototype and comparison

All32 raw model outputs and16 guided deliveries reviewed. Same frozen checkpoint,
no training. Runtime56.5s,peak sampled Metal driver1.532GiB,
swap growth0.0MiB. Source/data/protocol/engine and output hashes verified;
inference weights unchanged. Nine tracker/guard tests pass. CLI demo verified that
attempting to pour an empty jug is rejected and replaced with refill-then-serve.

| Measure | Story only | State + plan guidance |
|---|---:|---:|
| Raw state-compatible continuations |8/16|10/16|
| Raw readable continuations |8/16|11/16|
| Raw outputs accepted by closed grammar |1/16|0/16|
| Deterministic fallbacks |15/16|16/16|
| Delivered symbolic validity |16/16|16/16|

All16 guided deliveries are readable in review. These successes are deterministic
renders of verified plans: ZERO guided model drafts were delivered unchanged.
Ten semantically reasonable guided drafts were also rejected by the strict grammar.
Guard rejection is NOT evidence all drafts are wrong; it is a significant interface
limitation. Raw state-compatible is weaker than exact plan-following: several valid
continuations add narrated actions beyond the supplied plan. Small unblinded sample,
not statistical evidence or broad reliability guarantee.

Frozen raw gain threshold+4 fails (observed+2). Readability retention and hybrid
symbolic validity pass. Model-usefulness criterion>=8 accepted drafts fails.
The prototype establishes a working structured-event→valid-action→checked-renderer
pipeline for these four families,not a successful free-prose model or learned tracker.
Both arms have access to the same fallback only in their separately reported delivery
results; the baseline RAW comparison has story input only. No hidden credit to model.

No further training/model promotion. For useful reliable output now, the deterministic
renderer is sufficient within this narrow schema. For richer prose, next define a
verifiable output contract or test the existing stronger writer under a new frozen
comparison; do not simply widen acceptance rules to fit these16 observed answers.
Natural-language event extraction remains outside this prototype.

[Decision](records/tracker-writer-decision.json),[review](records/tracker-writer-review.json),
[raw and delivered samples](TRACKER_GUIDED_WRITER_SAMPLES.md),
[example input](../examples/tracker-writer-case.json),
[prototype](../scripts/tracker_guided_writer.py). All work local;no commits/pushes.

## September27,2026 — versioned system prompts and tracked-writer command

## Result: implementation complete; concise default retained

All32 generations reviewed. Legacy arm reproduced previous guided completions exactly;
USER messages byte-identical between arms. SYSTEM message was the only prompt change.
Model weights unchanged. Comparison runtime65.1s,peak sampled driver
1.707GiB. No training,downloads or new checkpoints.

| Measure /16 | Concise legacy | Explicit candidate |
|---|---:|---:|
| State-compatible raw output |10|2|
| Readable raw output |11|3|
| Verified plan compliance |5|1|
| Guard acceptance |0|0|

Explicit prompt failed adoption gates. It caused malformed action/JSON fragments,
wrong locations/ownership and invented remaining quantities. This small reused-case
comparison supports retaining the concise prompt for this checkpoint; it does not
establish that detailed system prompts are generally harmful. Single unblinded review,
with baseline state/readability ratings reused after exact equality checks.

Implementation: `scripts/writer_prompts.py` centralizes both prompt versions;
`scripts/write_tracked_story.py` is a model-backed tracked-writer CLI with native chat,
verified local weights,FP32,version selection and attributed checked fallback.
`docs/records/writer-prompt-policy.json` keeps legacy as measured default.
`ask_small_sft.py` shares the module and accepts `--story-prompt explicit` as opt-in;
its older checkpoint/default remain unchanged and were not tested by this comparison.
Historical training packs and completed evaluator snapshots remain unchanged.

Actual CLI generation reproduced the matching legacy evaluation output and delivery.
The deterministic fallback remains conservative; centralizing prompts did not fix it.
No further prompt sweep,training or promotion queued.

Run the tracked writer in the pinned environment:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 python scripts/write_tracked_story.py examples/tracker-writer-case.json
```

Use `--prompt-version explicit` only to explore the rejected candidate. Output includes
raw draft,prompt version,state,plan,and whether delivery came from model or fallback.

[Decision](records/writer-prompt-decision.json),[review](records/writer-prompt-review.json),
[samples](WRITER_SYSTEM_PROMPT_SAMPLES.md),[CLI verification](records/writer-prompt-cli-check.json).

## September27,2026 — larger writer comparison completed

[Protocol/results](LARGER_WRITER_COMPARISON.md), [reviewed samples](LARGER_WRITER_SAMPLES.md),
[decision](records/larger-writer-decision.json). Sixteen fresh entity combinations,
same familiar story templates, identical concise guidance and authored correct plans.
Latest adapted360M FP32 versus downloaded original1.7B FP16, separate processes.
State-compatible goal progress10→12/16; readable14→13/16; strict plan compliance3→6/16.
Partial progress counts for state compatibility, not full-plan success. All32 reviewed.
Frozen promotion gates fail; no default change or additional training. Size, adaptation,
and precision confounded; no general reasoning claim. Closed grammar accepts0 in both.
Driver peaks1.561/4.986GiB; no swap growth. Weight/manifest/artifact hashes verified;
9 tracker tests pass, scripts compile. No jobs or review pending; no commits/pushes.

Recommendation: use existing verified deterministic renderer for reliable bounded
tracking output; pause free-prose writer training. If richer wording is required,
next define permitted paraphrases and a validated output contract first. Otherwise
no further model work is needed for this narrow application. Original test unopened.


## September27,2026 — critic experiment resource stop

[Protocol/outcome](CRITIC_WRITER.md), [all generated text reviewed](CRITIC_WRITER_SAMPLES.md),
[decision](records/critic-writer-decision.json). User predicted some fixes but continued
unreliability. Attempted original1.7B FP16 writer→critic→revision on16 fresh entity
combinations under6GiB driver/8GiB RSS/128MiB swap-growth caps.

Initial draft stopped after12 at6.055GiB driver. One documented recovery cleared
unused MPS cache between generations:16 drafts completed, peak5.672GiB, first12
exactly reproduced. Critic then stopped after3 reviews at6.151GiB despite cleanup.
Zero swap growth in all stages. No revision, no efficacy comparison, no evidence
that critic fixes mistakes. Three reviews correctly approve already-correct drafts.
All generated outputs reviewed, including matching initial12. Completed draft scores:
state-compatible10/16, readable13/16, full-plan8/16; these are baseline only.

No training/default changes, no active jobs or pending review. Failed artifacts and
source snapshots preserved; completed draft before/after weights match. Failed stages
lack post-run weight fingerprints, so full-stage hash verification is unavailable.
Nine tracker tests pass; scripts compile. No commits/pushes; original final test closed.

Next concrete task, if continuing: investigate critic memory with a separately frozen,
short-output resource smoke test before another full comparison. Do not automatically
retry this experiment, raise caps, or claim criticism failed on quality. Existing
verified renderer remains the reliable bounded-output path.


## September27,2026 — authorized11GiB retry stopped on swap

User explicitly authorized11GiB driver cap. [Protocol/outcome](CRITIC_WRITER_11GIB.md),
[all five reviews inspected](CRITIC_WRITER_11GIB_SAMPLES.md),
[decision](records/critic-writer-11gib-decision.json). Reused completed16 drafts,
unchanged cases/prompts/model. Critic stopped after5 at8.826GiB driver, below cap,
because system swap grew2223.31MiB (2.171GiB), exceeding retained128MiB guard.
Peak process RSS2.556GiB; these metrics must not be summed as independent pools.
No Metal OOM exception; our guard stopped the process. Sampled limits can overshoot
within a generation. Other system activity cannot be excluded from swap attribution.

Four correct approvals, then one false PASS on an incorrect bag-location draft.
Critic invented ownership and wrong-actor bag movement, missed actual contradiction,
and its error list conflicted with PASS. All five reviewed; first3 exactly reproduce
prior stopped run. No revisions, no overall repair-effectiveness conclusion.
No training/default changes, no active jobs or pending reviews; no further retries.
Manifest/artifact/dependency hashes verified; failed critic lacks post-run weight
fingerprint. Nine tracker tests pass; scripts compile. Original test unopened.

Next concrete task if continuing: define a lower-memory critic protocol (short verdict
and one specific error) and resource smoke before a full comparison. Do not raise
caps again or disable swap guard by default.11GiB has not been established as a
comfortable sustained budget for this workload. Keep deterministic verified output.


## September27,2026 — token-interval cleanup and completed critic comparison

[Results](CRITIC_WRITER_LOWMEM.md), [all48 reviewed outputs](CRITIC_WRITER_LOWMEM_SAMPLES.md),
[decision](records/critic-writer-lowmem-decision.json). User requested lower memory.
Implemented sampling and unused MPS cache cleanup every8 generated tokens, preserving
live model/KV tensors, FP16, prompts and192/96 token limits. Existing11GiB driver,
8GiB RSS,128MiB swap-growth guards retained. No quantization or training.

Matched smoke reduced peak driver8.826→4.459GiB with identical output tokens and
zero new swap. Full16 critics peaked4.542GiB,16 revisions4.214GiB, both zero new
swap, no truncation. First5 critiques exactly reproduce prior outputs; all completed
stage weight fingerprints unchanged. Nine tracker tests pass; scripts compile.

Quality unchanged: state-compatible10/16, readable13/16, full-plan8/16 before/after.
Zero repairs, zero damaged correct drafts. All16 critiques begin PASS;8 false approvals
against full-plan rubric. One mixed valid issue and3 feedbacks with false accusations.
15 revisions exactly reproduce draft; one only clarifies grape-juice wording. Frozen
quality gates fail; no critic pipeline/default promotion. All48 outputs reviewed.

Memory optimization is validated for this workload, not all models or sequence lengths.
No active jobs/reviews, no commits/pushes; original final test untouched. Next useful
step is reuse tested token-interval cleanup in future inference paths when needed;
do not spend more runs on this same-model critic loop without a changed hypothesis.
Keep deterministic validation/rendering for reliable supported tracking output.


## September27,2026 —1.7B plan realization SFT passed pilot

[Protocol/results](PLAN_SFT.md), [80 reviewed outputs](PLAN_SFT_SAMPLES.md),
[decision](records/plan-sft-decision.json), [kept candidate](records/plan-sft-candidate.json).
Fresh original1.7B FP16 parent plus1,572,864 FP32 LoRA parameters,160 updates,
256 checked task examples/128 contrast pairs plus64 reviewed prose examples.
Training is supervised answer-only, not RL or independent learned tracking.

Reserved32 task cases: full-plan15→27/32; both branches correct3→12/16.
Familiar wording8→16/16; changed wording7→11/16. Prose6→7/8. Canonical guard0→26/32
is diagnostic only; manual semantic score27/32. All80 generations reviewed.
14 old failures repaired,2 previously correct supply cases regressed. Family scores:
supply7→6/8,location3→8/8,ownership4→8/8,tools1→5/8. All5 remaining failures in
changed-wording group. Eight prose checks do not establish broad language retention.
Single seed/small synthetic set with supplied gold plan; no autonomous-reasoning claim.

Smoke passed4.271GiB driver. Pilot353.1s,peak6.239GiB,zero swap growth. Base weights
unchanged,adapter changed,saved tensors equal live; fresh adapter evaluation passed.
Parent/adapter inference4.553/4.497GiB,zero swap. Hash verification,9 tracker tests,
compilation passed. No active jobs/reviews. No commits/pushes; original final test closed.
User predicted plan-following gain with prose preserved; bounded results support that,
with two task regressions. Keep candidate adapter; existing defaults unchanged.

Next concrete task: freeze this candidate and confirm on another independent set of
changed-wording supply/tool cases plus prose before integrating as preferred writer.
Do not train on this reserved set or queue automatic sweeps. Weights/data remain local
ignored assets; candidate record identifies exact adapter and result hashes.


## September27,2026 — frozen adapter fresh confirmation

User clarified fresh testing, not further training. [Results](PLAN_SFT_CONFIRMATION.md),
[80 reviewed generations](PLAN_SFT_CONFIRMATION_SAMPLES.md),
[decision](records/plan-confirmation-decision.json),
[confirmed candidate](records/plan-confirmation-candidate.json). Same exact160-update
adapter and original parent,32 fresh paired tasks/all changed wording plus8 new prose
prompts. No weight updates; original final test remains closed.

Full-plan16→28/32; both branches3→13/16; prose6→6/8. Family scores supply5→8/8,
location4→8/8,ownership5→7/8,tools2→5/8.13 repairs,1 regression. Four remaining errors:
self-return instead of storage; incomplete or shared chisel equipment; extra paintbrush
return-to-table action. Original pilot remains separate27/32 result; do not combine
as independent training seeds. All80 outputs reviewed, no pending jobs/reviews.

Canonical guard0→19/32;9 semantically valid adapter outputs rejected by narrow grammar.
No fallback credit. Prose consistency permits odd but noncontradictory additions;
several pass-rated outputs are stylistically weak. Two clear errors remain (premature
kite flight, flour/table contradiction). Small single unblinded evaluation, not broad
language proof or autonomous tracking: both models receive verified facts/plans.

Parent/adapter driver peaks4.530/4.476GiB,zero swap growth,90.8/76.6s. Inference
weights and candidate artifact unchanged; source/data/output hashes verified.9 tracker
tests and compilation pass. No training/default change/commits/pushes.
Next concrete task: expose confirmed1.7B adapter as an opt-in tracked writer with
explicit model/fallback attribution; preserve validation and existing defaults until
that integration is tested. No automatic additional training or prompt sweep.


## September27,2026 — opt-in1.7B tracked writer integrated

[Usage and runnable commands](TRACKED_WRITER_USAGE.md),
[3 live integration checks](records/tracked-writer-integration.json).
`scripts/write_tracked_story.py --writer plan-1.7b` selects confirmed adapter;
default remains `small` with existing checkpoint/prompt policy. Larger uses legacy
prompt by default,FP16 base,verified adapter and confirmation hashes. Every8-token
cache cleanup/memory checks apply. Original validator and fallback unchanged.

Output preserves raw draft and attributed delivery; adds writer/model/base precision,
memory and truncation metadata. Real accepted locket retrieval source=model; wrong
self-return of ukulele becomes correct storage with source=deterministic_fallback.
Both larger examples exactly match saved confirmation;default exactly reproduces
prior legacy evaluation. All3 outputs reviewed.9 guard tests,compilation/help pass.
Maximum driver4.377GiB,zero swap growth. No jobs/reviews/training/default changes.
No commits/pushes; original final test and prior snapshots untouched.

Next concrete task: try the opt-in writer on user-chosen structured stories and
inspect raw-versus-delivered output before deciding whether any new capability or
training is needed. Closed grammar still rejects valid paraphrases; this integration
does not claim arbitrary-language verification or independent learned tracking.


## September 27, 2026 — local tracking workbench

Built the [batch runner and failure viewer](TRACKING_WORKBENCH.md), preserving
raw/model/fallback/manual-review distinctions. Added optional original 1.7B writer
for paired comparisons, state replay and typed-action checking. 20 focused tests
pass; four live calls reproduce prior evidence, peak driver 4.411 GiB with no
positive swap growth. Browser filters, replay, import, review editing and responsive
layout verified. [Evidence](records/tracking-workbench-integration.json). No training
or checkpoint promotion; all local and uncommitted.

## September 27, 2026 — Qwen reasoning baseline started

User approved a reasoning-capable foundation plus conditional verified adaptation.
[Protocol](QWEN_REASONING.md) pins Qwen3-1.7B and a separate runtime. Downloaded
weights verified;2,400 training candidates and24 development tasks independently
audited.48 confirmation cases reserved. Nine scorer/data tests pass. Thinking
and direct memory smokes both solve two cases, after correcting a case-sensitive
room scorer; original outputs retained. Full paired baseline running sequentially.
No training or existing checkpoint changes yet.

## September 27, 2026 — small thinking model baseline completed

[Qwen3-1.7B reasoning comparison](QWEN_REASONING.md): FP16 direct completed, but
thinking hit system swap guard in case3. One controlled local4-bit MLX conversion
reduced resource use and enabled both full arms.1536-token cap left10/24 thinking
answers unfinished; a fixed4096-token comparison reduced that to3. All original
token prefixes exactly reproduced, no answer-based retry selection.

Same quantized weights: semantic direct16/24→thinking21/24; tracking3→8/8,math7→7/8,
planning6→6/8. Six fixes/one regression. Strict format12→21/24 is separate.
Peak MLX active+cache1.617GiB,RSS1.320GiB,zero new swap; generation27.1s versus377.6s.
Nine tests,2,424 independent label checks,all final outputs accounted for.
[Decision](records/qwen-reasoning-decision.json),[samples](QWEN_REASONING_SAMPLES.md).

No supervised training or RL:21/24 baseline leaves only3possible gains, below
the predeclared4-answer adapter gate. Easier2,400-example curriculum stays unused;
48 confirmation cases reserved. Need harder useful evaluation/concise-reasoning
objective before training. No jobs pending, prior checkpoints/final test intact.

## September 28, 2026 — concise reasoning trained, accuracy tradeoff rejected

User approved addressing Qwen3-1.7B repeated checking. [Frozen protocol/results](QWEN_CONCISE_REASONING.md)
and [decision](records/qwen-concise-development-decision.json) record448 checked
training/prose examples,112QLoRA optimizer updates and a separate two-update smoke.
Training took211.7s;1,605,632adapter parameters changed with byte-identical frozen
parent tensors. Peak active1.590GiB,RSS1.429GiB,no new swap.18 focused tests passed.

Harder semantic22→15/24 (planning7→1/8); old regression21→20/24. Two unfinished
old cases became correct but three old correct answers regressed. No adapter
answer hit the output ceiling.14 mutually correct harder cases used96.1% fewer
median tokens; speed did not compensate for accuracy loss. Manual prose5→5/8,
with different failures. All112 compared outputs reviewed (88 fresh,24 preserved
parent regression outputs). Single seed/synthetic tasks/unblinded prose review.

Candidate rejected; reserved48 confirmation and original final test untouched.
No new default, continuation, RL, sweep, commits or pushes. Keep parent and all
failed artifacts. Next design a stopping-only curriculum retaining verified useful
reasoning, not another run of aggressive short-template imitation. No jobs pending.

## September 28, 2026 — verified native stopping pairs, no net gain

[Protocol/results](QWEN_STOPPING.md), [decision](records/qwen-stopping-development-decision.json).
User authorized next approach. Generated24 fresh Qwen3-1.7B parent traces;22 had
correct final answers but only12 prefixes passed a manual intermediate-step and
boundary audit. Created12STOP/12CONTINUE pairs plus32 existing prose examples.
Three passes,42fresh QLoRA updates,148.3seconds,1,605,632parameters changed. Parent
fingerprint unchanged; reload exact. Peak active2.543GiB,RSS1.429GiB,no new swap.

Original accuracy21→22/24, harder22→21/24; combined43/48 unchanged. Three fixes and
three regressions across48 tasks. Original unfinished3→1, harder1→2. Matched-correct
median tokens grew4.7% harder/4.2% original. Prose5→4/8, subjective unblinded review.
A closed-thinking response still repeated room names until cutoff; reporting and
regression test now count it unfinished.23 focused tests pass.56 new adapter task/
prose outputs scored/reviewed, compared with56 preserved parent outputs.

Post-hoc training-context diagnostic: closing-target NLL5.1499→1.4179, continuation
NLL0.1918→0.2063. Improved fit did not transfer into reliable independent stopping;
small sample/one seed/recipe changes prevent a causal conclusion. Candidate rejected,
confirmation48/original final test untouched. No RL, default change or queued run.
Next design and audit fresh model-attempt data and held-out gates before considering
reward-based training. No commits or pushes; local ignored weights/data preserved.

## September 28, 2026 — Six local tools and real-model integration

User authorized building calculator, scratchpad, world-state tracker, route
checker/solver, local document search and failure collector. Implemented shared
strict JSON dispatch, bounded backend-independent agent loop, original-parent
Qwen wrapper, SQLite persistence, tool allowlists, operator review/export and
exact-prompt per-database evaluation quarantine. No model training or weight edits.

18 focused tests pass. Nine CLI demo requests exercised all six tools. Original
Qwen3-1.7B, four-bit, nonthinking greedy generation: first four-case integration
run had correct calculator calls2/2, invalid route-solver calls despite a correct
final answer, and a rejected route repeated as the final answer. Clarifying route
arguments fixed solver invocation on the same development examples; calculator2/2
and solver passed, but checker/repair emitted malformed JSON. Both runs3/4 final
answers; do not label this a held-out gain or reliable self-correction.

Runs: `model-tools-20260928T173201096871Z` (5.77s, active1.623GiB,RSS1.299GiB)
and `model-tools-20260928T173508751825Z` (3.74s, active1.526GiB,RSS1.319GiB).
No new swap, pending GPU jobs, reserved-test access, commits or pushes. Failed
outputs preserved. [Guide and evidence links](MODEL_TOOLS.md). Next: fresh tasks
with frozen interface and separate tool-selection/arguments/feedback metrics.

## September 28, 2026 — Fresh paired tool comparison completed

User approved60 fresh tasks and predicted both solver use and repair become
reliable. Froze20 arithmetic,20 two-object tracking,20 directed-route tasks;
ran alone/tools on all60 and checker-only on20 routes,140 episodes total. Original
four-bit Qwen3-1.7B,nonthinking greedy generation,unchanged interface,one GPU job.
Arithmetic0→20/20;tracking5→0;routes0→0 under strict JSON scoring. Checker4/20,
zero correct final answers with successful matching checks. Only arithmetic passed
predeclared gate. Tracking never selected the tracker; route protocol failures
included correct solver output reformatted as invalid JSON. A checker call used
a model-altered graph, showing why canonical problem data must be host-bound.

Run `tool-comparison-20260928T174628Z`,209.1s,active1.760GiB,RSS1.319GiB,zero new
swap.22 focused tests,source/data/protocol hashes and140 correctness flags verified.
[Full interpretation](TOOL_COMPARISON_RESULTS.md). No training,weight changes,
reserved-test access,workbench promotion,commits or pending GPU jobs. Next improve
protocol/selection and canonical inputs before another fresh evaluation; retain
calculator assistance as the useful outcome. This is not a general-intelligence
comparison and does not measure native thinking mode.

## September28,2026 — Tracker contract correction and unsuccessful model validation

User requested a fix after confirming deterministic tracker behavior. Added
explicit operation contracts,event semantics,init-before-apply instructions and
an executable example. Engine unchanged. Tested20 fresh stories with old versus
new descriptions,tracker-only in both arms:3/20 each,zero successful calls;2 fixes,
2 regressions. Revised model skips initialization and sometimes copies example
entities. No claim of repaired autonomous use.29 software tests pass; all20 cases
replay correctly through wrapper with supplied events. [Results](TRACKING_INTERFACE_RESULTS.md).
Run `tracking-interface-20260928T175453Z`,62.66s,active1.765GiB,RSS1.321GiB,no swap.
No training,promotion,reserved-test access or pending GPU jobs. Next: host-managed
setup and validated event extraction; not implemented in this turn.

## September28,2026 — Host-managed tracking and event interpretation pilot

User approved code-controlled initialization and event validation. Built guided
wrapper:host declares entities,model selects legal event per sentence,host validates
and applies it,simulator answers. Strict rejection,no reference-event substitution.
Fresh20-story matched pilot:generic4/20,guided0/20;all initialized,all guided episodes
stopped on malformed/type-invalid choice.9/25 accepted choices matched reference
out of165 total story events. Do not promote; software setup fixed but interpreter
unreliable. [Results](GUIDED_TRACKER_RESULTS.md).32 software tests pass.
Run `guided-tracker-20260928T180011Z`,62.41s,active1.772GiB,RSS1.319GiB,zero swap.
No training,weight changes,reserved-test access,pending GPU jobs,commits or pushes.
Next verify interpreter capability independently before further prompt tweaking.

## September28,2026 — Thinking-mode diagnostic explains tested choice failures

User asked why simple interpretation fails. Audited pinned runtime/tokenizer,
verified file hashes and16 rendered prompt-ID comparisons. Replayed8 first-event
movement prompts under3 conditions:nonthinking greedy1/8,nonthinking sampled1/8,
native thinking with same sampler8/8. Greedy reproduced prior outputs exactly;
all conditions had2048token limits and none truncated. Mode is a major contributor
on these cases; prior nonthinking failures are not proof of general inability.
[Full diagnosis](TRACKER_DIAGNOSTIC_RESULTS.md). No fresh benchmark claim.
Run `tracker-diagnostic-20260928T180812Z`,46.82s,active1.598GiB,RSS1.320GiB,no swap.
Thinking median594.5tokens/5.329s versus7/~0.4s. Two scorer tests pass. Next fresh
full-story native-mode evaluation across all event types; no follow-up launched.
No weights changed,reserved-test access,pending GPU jobs,commits or pushes.

## September28,2026 — Fresh full-story native-mode validation

User approved following the mode diagnosis with full stories. Froze20 fresh
stories covering all4 event types;40 matched guided episodes,same sampler/budgets,
mode toggle only. Thinking10/20 final answers and exact event sequences versus
nonthinking0/20;10fixes,no regressions. Thinking103/107accepted events correct,
165scheduled.8token-limit stories,1completed semantic-error story,1false abstention.
Six timeouts on placement.18/20gate failed;retain improvement,do not promote.
[Results](NATIVE_TRACKER_RESULTS.md). No weight changes or learned-tracking claim.

Run `native-tracker-20260928T182148Z`,826.41s,active1.598GiB,RSS1.319GiB,no swap.
Median thinking4365tokens/38.618s;nonthinking fails early.36 focused tests and
independent all40 score/event recomputation passed. Prior artifacts/reserved tests
untouched,no pending GPU job,commits or pushes. Next inspect bounded completion
and semantic errors before any more training;no follow-up run launched.

## September28,2026 — Eight-event4096token diagnostic

User approved replaying8timed-out native event decisions with doubled response
cap. Exact prompts/options/model/sampler/seed;all8retained original2048token prefix.
All8finished,6correct,2wrong-room choices. Median2551.5tokens,22.868s full replay,
4.821s extra after2048. Gate≥5/8 passed;justifies separate fresh full-story test.
No claim of repaired whole stories:prior accuracy remains10/20.
[Results](TRACKER_BUDGET_RESULTS.md). Run `tracker-budget-20260928T183940Z`,192.48s,
active1.587GiB,RSS1.324GiB,zero swap. Hashes and template IDs checked. No weights
changed,reserved-test access,pending jobs,commits,pushes or follow-up launched.

## September28,2026 — Fresh4096-token story validation

User approved20fresh stories with unchanged native-thinking workflow and4K/event.
Final rooms18/20;exact full event sequences12/20;154/163accepted events correct,
165scheduled. No token-limit failures.1wrong completed answer,1no-match stop after
state corruption. Six correct answers hid other incorrect events. Combined18/20
gate failed. Nine wrong events mainly selected wrong subjects/targets;next focus
field fidelity rather than more tokens. [Results](NATIVE_TRACKER_4K_RESULTS.md).

Run `native-tracker-4k-20260928T184753Z`,1173.09s,132600tokens,median58.826s/story,
active1.591GiB,RSS1.320GiB,zero swap.37tests and independent scoring/hash checks
passed. Parent unchanged,no training,reserved-test access,pending jobs,commits or
pushes. Prior10/20uses different stories;no matched budget-gain claim. No further
experiment launched;all new cases remain development-only.


## September28,2026 — direct extraction, guards and successful small adapter

User authorized all three improvements. Implemented direct event JSON and a
rejection-only controlled-sentence validator; no oracle repair. Development28/32
triggered a predeclared fresh rank8 q/v LoRA pilot (1,605,632trainable parameters,
72updates,256checked synthetic extraction+32training-origin prose examples).
Base unchanged,adapter changed and reload verified;141s,1.385GiB peak,no swap.

Paired heldout extraction60/64→64/64;fully correct guarded stories6/20→20/20,
all165adapter events correct. Four event fixes,14story fixes,no regressions.
Objective preservation6/6→6/6;two prose samples each showed no obvious degradation.
All gates passed;keep candidate only for exact controlled grammar.66 focused tests
pass. Full provenance,limits and run IDs in [results](DIRECT_EVENTS_RESULTS.md).
No reserved tests,weight merge,commits,pushes or pending jobs. No claim of broader
reasoning/general-language improvement or known reliability outside this small suite.


## September28,2026 — five-step expansion executed; new-name acceptance failed

User requested a five-step plan and serial execution. Added strict contracts,
streaming100-event tracking,typed location/holder/evidence answers,atomic resumable
journals,and a localCLI. Frozen adapter scale suite passed12/12executions of six
stories over two seeds,680/680events,up to6people/8objects/5rooms. No weights changed.

Fresh CLI suite completed1/4stories:three rejected `front den`→`den`. No wrong
state updates.64/64retained extraction. Both live resumes matched uninterrupted
outcomes;onlyonecompleted,because the other correctly reproduced its failed
extraction. Completed replay used no model.86tests pass;802rawgenerations and hashes
audited. Peak1.225GiBactive,1.321GiBRSS,no swap. No broad promotion.

Initial acceptance harness wrongly attempted replay of a failed journal;CLIrefused.
Failed snapshots preserved;completion run executed only previously unexecuted
checks. [Results](TRACKER_EXPANSION_RESULTS.md) document limits,allrunIDs,usage and
next copying-fidelity target. No pendingjobs,training,commits,pushes or reservedtests.


## September29,2026 — independent constraints,copying adapter and historical tool

User authorized three independent improvements. Built final-JSON token-trie masking
from declared entities only,a separately trained copy adapter,and read-only journal
history with host-bound tool interface. Frozen comparison:baseline95/96fresh,
constrained95/96(schema96/96),copy96/96. All64/64retention and4/4stories. Copy lost
multiplication/sorting preservation (4/6vs6/6) and contradicted glove-story agency;
rejected. Minimum two-net-fix gain gate impossible with onebaseline error;tests not
changed post-hoc. Original adapter remains default;constraints explicit experimental.

Training136updates/544examples,297s,1.467GiBpeak,no swap;base unchanged,adapter changed,
saved/reloaded exact. 101tests pass;744recorded generations audited. Historical
queries and both variant CLI integration examples passed without journal changes.
MLX mask full_like/EOS-prefetch compatibility defects fixed;first constrained run
with0scored cases preserved,then same-suite compatibility evaluation completed.
[Results](INDEPENDENT_TRACKER_RESULTS.md) link protocol,metrics,usage and limitations.
No pending jobs,reservedfinals,weight merges,commits or pushes.


## September 29, 2026 — prompt-only and trained tool use

Implemented both requested approaches with calculator and host-bound validated
history. See [results](TOOL_LEARNING_RESULTS.md),[protocol](TOOL_LEARNING_PROTOCOL.md)
and[usage](TOOL_LEARNING_USAGE.md). Prompt-only versus352-example/88-updateLoRA:
exact calls2/16→15/16,history1/8→6/8,total22/32→23/32,but clarification5/8→1/8,
retention64/64→63/64and objective preservation6/6→5/6. Rejected trained replacement;
default unchanged. Native thinking enabled in both. No RL,base weights unchanged.
Peak2.475GiBMLX,zero new swap,372s pilot.87focused tests and208-case/232-generation
read-only audit pass. Simulator fixtures isolate tool use; do not claim model
story ingestion. No pending work,commit,push or automatic additional training.


## September 29, 2026 — combined frozen adapters

[Results](COMBINED_TOOLS_RESULTS.md). Implemented original routing,trained tool
proposals,exact host rendering and verified switching with one base.40fresh cases
plus preservation,three serial arms. Corrected scores22/40original,31/40trained,
18/40combined;router15/40and only one tool call. Reject automatic combination;
original default and weights unchanged. All72legacy outputs exactly preserved.
Audit caught three holder-label bugs; rescored immutable outputs without reruns.
Held-result renderer and pre-generation-failure metadata guard fixed and tested.
101tests;336-case/370-generation/34-call audit;peak1.939GiBMLX,zero new swap.
No pending jobs,commits,pushes,training or original reserved-test access.


## September 29, 2026 — explicit caller modes

[Results](EXPLICIT_MODES_RESULTS.md), [usage](EXPLICIT_MODES_USAGE.md). Built
ordinary/tool modes using original answers,trained proposals and exact host values.
Fresh scores17/40original,31/40trained,33/40explicit; explicit32/32complete and1/8
ambiguous. Two fixes,no new regressions versus trained;72legacy outputs identical.
Full acceptance fails total/ambiguity,so opt-in only. No training or weight changes.
114tests and336-case/367-generation/58-call audit pass. Gold history independently
verified before runs; no label correction. Explicit34.8s fresh inference,1.800GiB
peakMLX,zero new swap. All jobs complete; no commit,push or reserved-test access.


## September 29, 2026 — evidence-carrying project memory

User chose the memory pathway. Added `project_memory.py`, a read-only query CLI,
six fictional notebook claims, and `docs/PROJECT_MEMORY.md` lesson/contract.
Separates valid time from knowledge time; retains correction chains and reports
conflicts/unknowns with evidence. 12 new tests and 10 existing history tests pass;
new tests also passed in system Python. No full-suite or model-performance claim.
No model, training, personal-data import, deployment, commit or push. Next: frozen
raw-notes versus tool-assisted model evaluation.


## September 30, 2026 — model-memory integration and bounded partial pilot

Implemented read-only natural-language memory CLI using the same frozen accepted
adapter as raw-record comparison.37 focused tests pass. Fresh24-case/48-generation
pilot stopped during fourth generation at156.12MiB system swap growth (cap128MiB).
Three outputs saved; correct tool call fixes one raw answer, another call confuses
valid and knowledge dates. No aggregate reliability claim. Snapshot preserved,
CPU replay and model hashes checked; no retry, training, default change or push.
See [full results](PROJECT_MEMORY_INTEGRATION.md). Next: separately documented
continuation for45 incomplete slots once resources permit, keeping protocol fixed.


## September 30, 2026 — user-authorized swap allowance increase

Project-memory entry points now pass512MiB swap-growth allowance; shared runtime
default remains128MiB. Other guards unchanged. Six guard tests and14 integration
tests pass. No inference restarted or original snapshot/protocol edited.
See [amendment](PROJECT_MEMORY_RESOURCE_AMENDMENT.md).


## September30,2026 — requested restart resource-stopped again

User authorized restart. New continuation preserves original3 outputs and skips
completed slots;3 scheduling tests pass. Run
`project-memory-continuation-20260930T132118138738Z` stopped during Cedar-02/raw
at1703.69MiB system swap growth (cap512MiB),4.51s,zero new outputs. MLX1.991GiB,
RSS1.120GiB. CPU audit passes17source/2data files,3 inherited outputs and2 calls;
parent and model hashes unchanged. No automatic retry or further cap change.


## October1,2026 — authorized2.5GiB restart finished inference; audit complete

Project-memory swap-growth allowance increased to2560MiB per user request.
Continuation `project-memory-continuation-20261001T155859049041Z` produced45 new
outcomes plus3 preserved ones. Raw0/24, memory9/24; acceptance fails.
MLX2.002GiB/RSS1.321GiB,zero new swap,597.31s. Finalization assertion hit in-memory
list aliasing after all outputs saved; parent file unchanged. Snapshot preserved;
audit verifies48 outcomes/24 calls/17source/2data files and model hashes. Live
runner deep-copy fix verified;7guard+4continuation tests pass. No rerun, training,
commit/push or reserved-test access. See latest integration results and record.
