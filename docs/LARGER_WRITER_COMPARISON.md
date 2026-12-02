# Frozen larger-writer comparison

Protocol frozen before generation, September 27, 2026.

Compare latest paired2400 SmolLM2-360M adapter (FP32) with original downloaded
SmolLM2-1.7B-Instruct (FP16). Identical concise system instruction, verified state
and plan, native chat template, greedy decoding, maximum96 new tokens. No training.
These are candidate systems: size, adaptation and precision are confounded.

Sixteen fresh name/item/room combinations in the four existing rule families,
eight counterfactual pairs. Sentence templates remain familiar. Neither original
final test nor previous evaluation outputs enter prompts. This measures writing
from an explicitly supplied correct plan, not autonomous reasoning.

Directly review all32 raw drafts for state compatibility, readability and exact
plan compliance. State compatibility allows coherent extra actions; plan compliance
requires every planned action once in order, with no extra actions. Readability
requires coherent complete prose. Closed-grammar acceptance is diagnostic only;
fallback output does not count as model success. Review is single and unblinded.

Advance larger writer only if state-compatible >=12/16 and >=4 above small,
readability >=small, and plan compliance >=12/16 and >=small. Otherwise no promotion.
No prompt tuning or additional training in this comparison.

One model per process,16 generations each,15 minute cap per process. Resource
caps:6GiB MPS driver,8GiB peak RSS,128MiB swap growth. Larger FP16 inference has
previously run locally around4–5.23GiB driver. Sample after load and each generation;
these are sampled abort limits, not a hard allocation reservation. Stop on failure.
Preserve manifest, data, code, protocol and weight hashes. Complete output review.

## Completed comparison

All32 raw outputs reviewed; [samples and individual reasons](LARGER_WRITER_SAMPLES.md),
[review](records/larger-writer-review.json), [decision](records/larger-writer-decision.json).

| Measure | Adapted360M FP32 | Original1.7B FP16 |
|---|---:|---:|
| State-compatible goal progress |10/16|12/16|
| Readable continuations |14/16|13/16|
| Strict plan compliance |3/16|6/16|
| Closed-grammar acceptance |0/16|0/16|
| Peak sampled driver memory |1.561GiB|4.986GiB|
| Peak observed process RSS |1.359GiB|2.903GiB|
| Maximum sampled swap growth |0MiB|0MiB|

State compatibility permits partial progress and coherent extra actions; it is not
full success. Readability is distinct from factual truth: a fluent wrong answer can
pass readability. Repetition of the beginning is not a readable continuation.
Strict plan scoring rejects ambiguous storage actor and extra locking/transport.

Larger handles allfour supply cases correctly but still invents ownership, repeats
tool-story beginnings and fails to equip both workers. Only6/16 full plans pass.
Frozen gates fail: state gain+2 versus required+4, readability falls by1, and strict
plan compliance6 versus required12. Do not promote larger as reliable writer.
No tuning, further training or default change. Neither result proves size alone
caused differences. Fresh entity combinations reuse familiar story structures.
Both models receive authored correct state and plans; this is not learned tracking.

Both manifests and all saved evaluation/data/source/protocol/output hashes verified.
Native chat messages byteidentical between arms, weights unchanged before/after.
Nine tracker tests and Python compilation passed. Completed runs remain immutable.
All work local and uncommitted; original final test unopened. No jobs/reviews pending.

Practical recommendation: retain the verified deterministic renderer for this bounded
application. Do not spend another training block on these free-prose writers now.
If richer wording is needed, next specify permitted paraphrases and a validated
output contract before involving a model; otherwise the existing renderer suffices.

Run IDs: `larger-writer-small-20260927T174226Z` (29.5s), `larger-writer-large-20260927T174332Z` (28.7s).
