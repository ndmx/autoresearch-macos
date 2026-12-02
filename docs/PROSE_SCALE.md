# Larger prose dataset and smaller-model comparison

September 25, 2026. User authorized a stronger prose baseline and a smaller model
comparison. Pause targeted tracking curriculum and precision work. Train new models;
no existing checkpoints overwritten, no code/math/synthetic tracking in training.

## Data and hypothesis

Expand from50,000 to200,000 TinyStories GPT4 training records. Download64 verified
4MiB windows spread across the pinned2,227,753,162-byte source,256MiB total. Same
60–350-word and repetition/format filters as story-scale. Normalize/deduplicate
exact training matches. Exclude Jaccard>=.8 five-word-shingle near matches against
all2,000 prior story-validation plus129 pilot-validation records. Training-to-training
near duplicates are NOT removed at this larger scale; document that limitation.
Do not silently expand download quota if too few candidates. Fixed hash ordering.
Preserve raw ranges, source card/license, hashes, token cache and provenance.
Review16 hash-selected training stories; no claim all200,000 are editorially polished.

Hypothesis: an8.06M model trained on broader prose may approach the19.66M model's
quality with lower time/memory. No guarantee that either becomes a coherent writer.
This comparison isolates size configuration under one shared dataset and budget;
it does not isolate the effect of corpus size from prior experiments.

## Frozen training comparison

Architectures: four decoder blocks, widths192/384, three attention/KV heads,
head dimensions64/128;8,061,128 versus19,661,000 trainable parameters. Tokenizer8192
unchanged. BF16 embeddings, other precision unchanged. Context512 for both (previous
story runs used2048); intact continuous record packing, no discarded token tails.
This changes context relative to historical baselines; report historical comparisons
as contextual, not controlled evidence of improvement. No MoE or engineered tracker.

Fresh initialization, seeds42/43, paired identical data streams; weights cannot
be identical across different shapes. Batch16 ×512 =8192 tokens/update. Both sizes
4,096 updates /33,554,432 tokens each; NLL at1,024 and4,096, final generations only.
Equal token exposure is NOT equal FLOPs/wall time. Same inherited optimizer recipe,
width-scaled learning rates, existing token-progress cooldown and Muon schedule.
No model-specific tuning, best-seed selection, automatic extension, or extra arms.
A16-update smoke for each size checks real update/dtypes/memory before full launch.
One worker at a time; cap3,600 training seconds/4,200 total worker seconds. Stop and
report incomplete if cap or memory failure occurs; do not quietly change the budget.

Training is a bounded comparison, not a claim of convergence or a full corpus pass.
Measure exact tokens, observed records (including loader buffer), training seconds,
parameter count and sampled tensor/driver memory. Save optimizer state, RNG,
intermediate/final checkpoints, all outputs and immutable source/config snapshots.

## Evaluation and decisions fixed before full scoring

Same held-out65,536 new-story and16,384 pilot-story targets for every model. These
are previously used development streams, not a new untouched final benchmark.
Freeze16 fresh prose prompts plus8 old prompts before any full model scoring;
check exact normalized fresh prompt containment against new training and protected
validation, not proof of semantic novelty. Greedy96 tokens, same BOS/EOS stopping.
No inference tracker or scripted answers. Original specialist final test unopened.

All96 final outputs reviewed with size/seed labels hidden before key reveal.
Grammar/coherence/premise0–2, word length, repeated-four-gram fraction, empty outputs;
fantasy alone and truncation alone are not errors. A single reviewer and small
prompt set limit certainty. Report fresh/old separately plus combined summaries.

Prefer the small model only if BOTH seeds: both NLLs <=1.05×large; fresh grammar,
coherence,premise means each >=large-.125; fresh repeated4-grams <=large+.02;
no empty generations, mean fresh length >=.8×large; training time <=large.
A useful prose baseline independently requires BOTH seeds' fresh mean grammar>=1.75,
coherence>=1.25, premise>=1.25, >=12/16 outputs with coherence AND premise2,
and repeated4-grams<=.05. If neither meets reliability, retain comparison results
without declaring a good story model. Do not change gates after seeing results.

Verify dataset regeneration, all source/input/output hashes, full input streams,
optimizer counters, matching per-seed stream digests, correct checkpoint dtypes/
fingerprints and inference replay. No claim of bitwise replay of entire training.
All local/uncommitted; ignored weights/data need separate backup.


Preflight complete: 200,000 training stories /46,391,917 tokens regenerated exactly;
132 pack files verified. Exact normalized fresh prompts absent from202,129 training/
protected-validation records.16 fixed editorial samples reviewed, including causal
flaws retained under the unchanged rule.166 tests pass. Both-size16-update smoke
`prose-scale-20260925T193731Z-eefad9` completed with matched streams and changed
weights. No prediction received before full launch. Gates remain unchanged.

## Completed results

Run `prose-scale-20260925T193853Z-39624f` completed all four fresh training arms. Each received 4,096 actual optimizer updates / 33,554,432 tokens. These were weight-changing training runs, followed by frozen evaluation.

| Model / seed | Story NLL at 1,024 → 4,096 | Pilot NLL final | Training minutes | Fresh G / C / P (0–2) | Full C+P /16 | Repeated 4-grams |
| --- | --- | --- | --- | --- | --- | --- |
| small-42 | 1.6945 → 1.3828 | 1.3143 | 16.46 | 1.8750 / 0.2500 / 0.5000 | 0/16 | 8.19% |
| large-42 | 1.6120 → 1.2797 | 1.2110 | 26.89 | 2.0000 / 0.3750 / 0.5000 | 0/16 | 10.36% |
| small-43 | 1.6903 → 1.3863 | 1.3177 | 14.98 | 1.8750 / 0.3750 / 0.5625 | 1/16 | 4.74% |
| large-43 | 1.6065 → 1.2807 | 1.2190 | 27.79 | 2.0000 / 0.6875 / 0.8750 | 1/16 | 8.34% |

Lower NLL is better. G/C/P are grammar, coherence and preservation of the prompt’s premise. Full C+P requires both coherence and premise = 2; it is not universal story accuracy. All 96 outputs were reviewed in two label-hidden, hash-shuffled batches before key reveal. A pre-reveal rubric correction avoided inferring gender from a name alone. There were no exact duplicate prompt/completion score inconsistencies.

**Decision: do not replace the larger baseline with 8M, and do not call either size a useful prose model yet.** Small-model closeness fails both loss gates in both seeds and coherence/premise in seed 43. Both sizes fail the absolute quality gate. Each size has only 1/32 fresh outputs with full coherence and premise scores across its two seeds; the required threshold was 12/16 in each seed. The models learn better next-token prediction while still producing role confusion, repetition and unsupported object/state changes.

The 8M runs took 15.0–16.5 training minutes versus 26.9–27.8 for 20M: 39–46% less time. Sampled driver allocations reached 3.000 GB versus 4.019 GB (decimal GB), not guaranteed transient peaks or whole-machine memory. All workers released model tensors; no Metal failure occurred. Final story NLL is about 8% higher for 8M.

This establishes the size tradeoff at this recipe and token budget. It does not prove that small models cannot tell stories, that more training cannot help, or that data expansion alone caused a change versus older runs. Corpus, context, schedule and exposure differ from the historical experiments. The full new corpus contains 46.39M tokens, so 33.55M exposure is less than one complete pass; this is not a convergence claim.

## Verification and limitations

166 tests passed. The selected data and token arrays regenerated exactly; 132 pack files checked. Final verification checked 358 input/source/output hashes and matched 34 working-tree Python sources to the frozen snapshot. All four input streams were reconstructed; paired seeds match across sizes. Optimizer step counters, checkpoint parameter counts, dtypes, changed-weight fingerprints and all 8 checkpoints passed. All 16 held-out loss values and 96 generation strings replayed. This is checkpoint/inference verification, not a claim of bitwise reproduction of the whole training trajectory.

The legacy generator has an extra stop on token ID 1. Our tokenizer decodes that as a control byte, not EOS. An independent BOS-only generation audit reproduced all 96 strings and confirmed that no output selected ID 1; the inherited extra stop did not affect this comparison. Frozen run source remains unchanged. Before a future generator run, correct this shared stop-token assumption separately, with a regression check and a new source snapshot.

A single subjective reviewer, 16 fresh prompts and 8 reused prompts, greedy 96-token decoding, and previously used development loss streams limit the claims. No truncation or fantasy penalty by itself. Some training stories contain causal flaws, and training-to-training near duplicates were not removed. Original specialist final test remains unopened. No defaults changed; no further jobs are queued. All changes are local and uncommitted; ignored data and weights need separate backup.

## Evidence and next task

[Measured results](records/prose-scale-result.json), [ratings](records/prose-scale-review.json), [decision](records/prose-scale-decision.json), [all 96 samples](PROSE_SCALE_SAMPLES.md), [data verification](records/prose-scale-data-verification.json), [editorial review](records/prose-scale-editorial-review.json), [token audit](records/prose-scale-token-audit.json).

Next proposed task: evaluate one published TinyStories checkpoint on these same development prompts, with its native tokenizer and measured total parameter count, as a reference for our training setup. Do not compare raw token NLL across different tokenizers. Freeze decoding/rubric first and publish every output. This is a bounded reference check before deciding which training recipe to reproduce; it is not an automatic new training sweep. No reference weights downloaded or reference inference run in this phase.

The [original paper](https://arxiv.org/html/2305.07759v2) reports coherent stories from small models, but uses a different architecture and tokenizer. The author’s [33M model card](https://huggingface.co/roneneldan/TinyStories-33M) supplies a GPT-Neo training recipe with context 512, constant learning rate and gradient accumulation. These are research context, not evidence that our current models achieved the paper’s behavior. The exact published training-token budget was not established from the checked sources.
