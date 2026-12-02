# Embedding precision audit and matched training comparison

September25,2026. User authorized measuring BF16 update rounding and testing FP32
embeddings/moments before the next data intervention. No assumption that precision
explains story failures. Existing checkpoints and train.py remain unchanged.

## Frozen design

Use BOTH final16.8M-token parents from story-continuation-20260925T175635Z-8fc214.
For each, branch current BF16 embedding weights/moments versus FP32 weights/moments.
Promotion preserves every starting numerical value exactly; other weights/states
unchanged. Restore optimizer counters2048, CPU/MPS RNG, reconstruct/hash2048 prior
batches and continue from2049. Same corpus, batch4/context2048 and data order.
Both arms128 updates/1,048,576 tokens. LR held at parent's final .05×original base,
Muon momentum.95/weight decay0; Adam decay0. No additional schedule, seed or data sweep.
Four sequential workers, each training cap600s/whole-worker900s. Two-step smoke of
both precision arms first. Final optimizer counter2176, total17,825,792 tokens.
This is a short precision pilot, not another long general-training experiment.

FP32 embeddings also change forward normalization/gradient arithmetic. Comparison
therefore measures the entire precision intervention, not storage rounding alone.
No FP32 master-copy/BF16-forward scheme is being added; all other precision choices
remain as in parents. Float32 promotion cannot recover already rounded historical moments.

## Numerical audit

At FIRST full-batch update, for each embedding tensor clone the pre-update weight
and compute a shadow update in FP32 with the SAME gradient and pre-update moment
values, using the existing AdamW arithmetic in FP32. Do not feed shadow values into
training. Compare actual stored movement with shadow movement; report active-gradient
count separately. Denominator is coordinates whose FP32 shadow value changes, including
nonzero momentum effects with zero current gradient. This avoids calling untouched
zero-gradient coordinates lost updates. Also cast shadow result back to storage dtype
to measure pure final-storage rounding separately from reduced-precision moment math.
Repeat this exact first-update audit from reloaded parents during verification.
Actual changed-coordinate counts at steps1/32/64/96/128 show later movement, but are
not same-gradient shadow audits. One first-batch shadow audit is not all-training evidence.

## Evaluation and gates fixed before results

Before training and after128 updates: fixed new-story65,536-target and pilot-story
16,384-target NLL streams. Report initial precision-induced loss change separately
from within-arm learning. At final,16 greedy96-token story prompts from preceding
story-scale/decoding experiments; all64 outputs reviewed with precision/seed labels
hidden. Same grammar/coherence/premise0–2 rubric, repetition4-gram fraction and
lengths. Prior development prompts/single reviewer, not a fresh blind benchmark.
No QA claims or specialist final-test access.

Numerical diagnosis supported only if BOTH BF16 seeds leave at least10% of FP32-
shadow-changing coordinates unchanged and FP32 reduces that fraction to at most1%.
Adopt FP32 as a tentative engineering default only if this diagnosis is supported
and BOTH seeds meet: final new AND pilot NLL no more than1% worse than BF16; mean
grammar/coherence/premise not lower; repeated4-gram fraction at most .02 higher;
no empty outputs and mean word count at least80% of BF16. Otherwise retain both
arms as evidence and do not change defaults. Useful story improvement additionally
requires coherence gain at least.25/2 in BOTH seeds. No selection of a favorable seed.
Report measured time/memory rather than relying on the57MB storage estimate.

Verify all data/parent/source/output hashes, paired numerical starts, same streams,
state dtypes/counters and changed weights. Reload final checkpoints with correct
embedding dtype BEFORE loading weights; verify fingerprints and reproduce losses
and stories. Re-run first-update audits and independently count scores. Stop at
fixed budget. No commits/pushes; ignored data/weights remain local and not Git-backed.


Preflight: both-arm smoke `embedding-precision-20260925T183512Z-b621da` passed
updates, restored moments, exact numerical starts/data hashes and2,050 counters.
158 tests pass. No user prediction received before full launch; protocol unchanged.

## Results and decision

Completed `embedding-precision-20260925T183552Z-89c863`: four branches, each
128 real weight updates / 1,048,576 new tokens, ending at step 2,176.
[Machine-readable results](records/embedding-precision-result.json),
[blinded ratings](records/embedding-precision-review.json),
[gate decision](records/embedding-precision-decision.json),
[all 64 story outputs](EMBEDDING_PRECISION_SAMPLES.md).

| Measurement | Seed 42 BF16 → FP32 | Seed 43 BF16 → FP32 |
| --- | --- | --- |
| Unchanged coordinates among FP32-shadow changes, first update | 88.38% → 0% | 87.35% → 0% |
| Final new-story NLL, lower is better | 1.408993 → 1.408699 | 1.421771 → 1.421563 |
| Final pilot-story NLL | 1.340916 → 1.340499 | 1.340264 → 1.340146 |
| Grammar, out of 2 | 2 → 2 | 1.9375 → 2 |
| Coherence, out of 2 | .5 → .5625 | .625 → .5 |
| Premise, out of 2 | .25 → .3125 | .5625 → .5 |
| Repeated four-grams | 9.61% → 8.79% | 7.21% → 7.15% |

**Numerical diagnosis passes both seeds; adoption and useful-story-improvement
fail.** Seed 43 loses coherence/premise, so the predefined rule rejects a default
change. No favorable-seed selection. All outputs are nonempty, with comparable
lengths. Ratings are subjective, based on 16 reused development prompts per arm,
and are not a statistically established improvement or regression.

Initial new-story NLL BF16/FP32: seed 42 1.414442/1.414246; seed 43
1.427143/1.427122. Some final difference therefore exists before any training.
Within-arm new-story loss declines about .38–.39% in every branch; final FP32
advantage is only .021%/.015%. This is no substantial quality gain. The numerical
finding concerns the first batch at this low learning rate, not 88% of all historical
learning. FP32 also changes forward arithmetic and cannot restore past rounded bits.

Training time BF16/FP32 was 61.85/55.20 seconds for seed 42 and 68.93/54.26 for
seed 43; one sequential run per arm is not a throughput benchmark. Restored live
MPS tensors were 175.27/213.02 MB; sampled peak driver allocations 5.371/5.405 GB.
These are allocator measurements, not the nominal logical size of weights plus
moments. Each worker released all live tensors; driver cache remained .566/.653 GB.

Verification: 158 tests passed. Independently checked 229 input/source/output
hashes, reconstructed both 2,176-batch streams, checked paired numerical starts,
optimizer counters/dtypes, and verified every final checkpoint fingerprint. All
four first-update embedding audits reproduced exactly; all 16 initial/final loss
values and all 64 final story outputs replayed. **Full first-update model hashes
matched only for the two BF16 branches.** Both FP32 hashes differed, despite the
matching aggregate embedding audits. A fresh-process seed 42 replay also differed.
Do not label the complete FP32 training trajectory bitwise reproduced or assume
an unmeasured discrepancy is small. Final checkpoint inference is reproducible.

Keep the FP32 option and measured evidence, but leave training defaults unchanged.
Next: localize the first-update fingerprint discrepancy with per-tensor comparisons
in an isolated one-update reproducer before another FP32 training experiment. The
proposed story-supervision data intervention remains unstarted. No further training
sweep, commit or push; ignored datasets and weights remain local only.
