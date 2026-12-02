# Larger published TinyStories reference

September 25, 2026. User authorized the next larger checkpoint evaluation.

## Protocol frozen before generation

Evaluate only `roneneldan/TinyStories-28M`, revision
`52dabea9997faf578489d619249616926e54ed18`. Its config predicts about 52M total
parameters, slightly above the proposed 30–50M range. Verify loaded count.
The 33M-named model has a substantially larger embedding table and is not selected.
No training, sampling sweep, custom model change or additional checkpoint evaluation.

Reuse all 24 prompts, native bundled tokenizer, CPU FP32, torch2.6.0,
transformers4.49.0, four threads, greedy96 new tokens, native EOS, no added BOS.
No repetition penalty or retries for better outputs. Same unblinded single-reviewer
G/C/P0–2 rubric and fresh/old split as [previous reference](TINYSTORIES_REFERENCE.md).
Preserve historical ratings unchanged. Review all24 full outputs and all16 fresh
60-word excerpts; truncation or fantasy alone is not a failure. Publish all examples.

Absolute fresh gate unchanged: grammar>=1.75, coherence>=1.25, premise>=1.25,
at least12/16 with coherence AND premise2, repeated word4-gram fraction<=.05.
For a clear improvement over the19.70M reference, additionally require at least
three more fresh fully consistent outputs (>=6/16), no lower grammar/coherence/
premise means, and repetition<=previous+.02. These are practical decision rules,
not significance tests. Single checkpoint cannot establish two-seed reliability.
The60-word view checks length sensitivity without a separate adoption gate.

Verify pinned file sizes/LFS hash/local hashes, unchanged before/after model weights,
legacy attention-buffer equality, and all24 cached vs explicit no-cache token
sequence replays. Save immutable source/protocol/run records. Generation/replay
cap10 minutes. Standard library model only, no remote code. No cross-tokenizer NLL.
Verify whether native tokenizers match the earlier reference.

This is not a size-only controlled training experiment: publisher exposure/recipe
and training overlap are not established. Even with shared depth/tokenizer, width
and head dimension differ. Improvements cannot by themselves identify a cause or
prove that increasing our custom model's size would reproduce them.

## Results

Run `tinystories-larger-reference-20260926T000023Z-1288d6` completed. Generation plus independent no-cache replay took
49.75 CPU seconds. No weights changed; no training was performed.
No prediction received before generation.

| Metric | Previous published reference | Larger published reference |
| --- | --- | --- |
| Unique loaded parameters | 19,702,528 | 51,987,968 |
| Full coherence+premise, 16 newer prompts | 3/16 | 6/16 |
| Full coherence+premise, 8 older prompts | 5/8 | 4/8 |
| Full coherence+premise, all prompts | 8/24 | 10/24 |
| Newer mean coherence /2 | .8125 | .9375 |
| Newer mean premise /2 | 1.1250 | 1.3750 |
| Newer repeated four-grams | 4.17% | 3.29% |
| Older mean coherence /2 | 1.5000 | 1.1250 |
| All-prompt mean coherence /2 | 1.0417 | 1.0000 |

Both models score 2/2 mean grammar. **The larger checkpoint passes the predeclared
newer-prompt improvement rule, but fails the absolute reliability gate.** Newer
mean coherence remains below1.25 and only6/16 have full coherence+premise, versus
the required12/16. Results are mixed: older-prompt performance and overall mean
coherence worsen even while the number of fully successful outputs rises. Do not
call this a uniform win or statistical proof that size caused improvement.

Concrete gains: the fox searches for its missing brush coherently; the kitten is
lifted from the shelf to the floor; the deer crosses the bridge; Ella feeds the
hungry puppy. Continued failures: the duck searches for itself instead of the
mitten owner; a buried toy appears without retrieval; Noah becomes an older sister;
a written note inexplicably makes paper boats safe. Regressions include the sunk
boat floating without repair and Owen's missing boot becoming boots left at home.

The60-word sensitivity review gives7/16 full coherence+premise, versus3/16 for the
previous reference. The extra success is the bear eating fruit while saving cake:
the shorter excerpt ends before an unsupported claim of putting cake back in a
tree. This exposes a continuation error; it is not a reason to replace the primary
96-token result. Newer full completions average67.69 regex words, versus70.75 for
the previous reference; improvement is not explained by longer text alone.

## Size, comparison limits and verification

Loaded parameter breakdown: token embeddings25,731,584; position embeddings1,048,576;
remaining transformer parameters25,207,808. Count shared input/output weights once.
[Publisher config](https://huggingface.co/roneneldan/TinyStories-28M/blob/52dabea9997faf578489d619249616926e54ed18/config.json):
eight GPT-Neo blocks, width512,16 heads, alternating global/local attention, local
window256. Previous reference has eight blocks,width256,16 heads. All five tokenizer
files are byte-identical, so both use the same token budget and tokenization.
The published checkpoint name understates the actual loaded total size.

All eight downloaded files have verified sizes and local SHA-256; weights match
pinned LFS SHA-256. All16 legacy attention buffers equal the library's generated
buffers. All24 cached generation token sequences exactly match explicit no-cache
argmax replay. Before/after unique-parameter fingerprints match. Source, protocol,
input and output hashes verify; run snapshots and all historical records remain
unchanged. No loader failure in this run. Temporary pinned dependencies leave
`pyproject.toml` and `uv.lock` unchanged. Scripts compile; actual full inference,
replay, buffer and provenance checks passed. No unrelated suite rerun claimed.

One unblinded reviewer and one checkpoint per size, a small reused development set,
96-token greedy decoding, and unknown publisher training exposure/overlap limit
inference. Historical ratings were kept unchanged; this is not simultaneous blind
re-rating. No untouched final specialist test was opened. There is no evidence here
that merely resizing our custom model reproduces this result.

[All24 samples and16 excerpts](TINYSTORIES_LARGER_REFERENCE_SAMPLES.md),
[result](records/tinystories-larger-reference-result.json),
[review](records/tinystories-larger-reference-review.json),
[decision](records/tinystories-larger-reference-decision.json),
[tokenizer audit](records/tinystories-larger-reference-tokenizer-audit.json).

Next proposed task: one bounded checked-continuation fine-tuning pilot on this52M
reference, with an unchanged-parent control, held-out actor/object/goal combinations
and sentence orders, and both older/newer broad-story retention gates. Keep both
published parents; do not adopt the larger checkpoint as a universal replacement.
No training or further size sweep is queued. All work local/uncommitted; ignored
weights and run snapshots need separate backup.
