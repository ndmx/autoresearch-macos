# Lower-memory critic inference

September27,2026. User authorizes reducing memory footprint. Prior attempts cleaned
cache only after full generation; within-call accumulation is a plausible contributor,
not yet a proven root cause. Change only runtime resource handling: sample tensor,
driver,RSS,swap and release unused MPS cache every8 generated tokens. Preserve live
KV cache, model FP16 weights, exact prompts, greedy decoding and192/96 limits.
No output truncation, quantization, training or prompt changes.

First smoke on location-0-0, the prior8.826GiB/2223MiB swap-growth case. Success:
complete same generation with peak sampled driver<=6GiB, no>128MiB new swap,
and exact tokens matching saved11GiB attempt. If smoke passes, run all16 critics
and16 revisions sequentially in fresh processes, reusing original16 frozen drafts.
Stop on failure, no automatic retries. User11GiB driver cap retained as abort limit,
8GiB RSS,128MiB swap-growth cap,15min/stage. Checks before and after cleanup;
sampling does not guarantee capturing every transient allocation.

All output review and original quality gates retained: full-plan>=12/16 and gain>=4,
no state-compatible/readability regression, at most1 initially correct draft damaged.
No fallback credit; single unblinded review; no equal-compute retry control. Original
final test unopened. Previously examined cases make this a development continuation.
All records use separate lowmem names and immutable snapshots; earlier runs unchanged.

## Completed results

Smoke passed on identical location-0-0 prompt and tokens: peak driver8.826→4.459GiB,
zero new swap versus prior2223MiB growth. Runtime cache cleanup addresses measured
within-generation accumulation without deleting live KV cache. This supports a cache
contribution; not a complete allocator diagnosis. System-wide swap varies with other apps.

| Metric | Original draft | After critic/revision |
|---|---:|---:|
| State-compatible goal progress |10/16|10/16|
| Readable continuation |13/16|13/16|
| Full-plan compliance |8/16|8/16|
| Closed-grammar acceptance |0/16|0/16|

Zero repairs and zero damage to correct drafts.15 outputs unchanged verbatim; one
adds grape-juice wording without changing actions. All16 critiques begin PASS,
including8 incorrect full-plan drafts. One mixed valid observation (borrower storage)
and3 critiques with false accusations. PASS verdicts conflict with their own lists.
Single unblinded manual review; no hidden-reasoning inspection or general reasoning claim.
Quality gates fail. Do not adopt same-model critic loop as a correctness mechanism.

Full critic: peak driver4.542GiB, peak RSS3.697GiB,74.15s including load/hashes,
68.15s generation. Revision: peak driver4.214GiB, RSS3.699GiB,36.17s total,
30.44s generation. Zero new swap, zero truncated outputs. Driver and RSS are not
independent pools to add. Extra inference approximately98.6s of generation for no
quality gain here. Original draft reused; no redundant regeneration.

All48 outputs reviewed. First5 critiques match prior attempt exactly; completed
weights identical before/after; manifest/source/data/dependency/output hashes verified.
Nine tracker tests pass and scripts compile. Earlier failed snapshots unchanged.
No active work/review/training/default changes or commits. Original test unopened.

[Decision](records/critic-writer-lowmem-decision.json),
[smoke check](records/critic-writer-lowmem-smoke-check.json),
[review](records/critic-writer-lowmem-review.json), [samples](CRITIC_WRITER_LOWMEM_SAMPLES.md).
Next: reuse tested memory handling where necessary; stop this critic loop absent a
new hypothesis. Deterministic verified renderer remains reliable within its schema.
