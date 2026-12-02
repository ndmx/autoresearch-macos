# Tracker model diagnosis protocol

September28,2026, before inference. Replay first event of first8 guided pilot
stories,including failures,not a new benchmark or training data. Expected option
index is kept only in scorer. Compare exact same messages:
1. Greedy,thinking disabled (reproduction of prior behavior).
2. Sampling0.6/top-p0.95/top-k20,thinking disabled.
3. Identical sampling,thinking enabled.
Seed42,2048token cap for all arms,4096context. Old32token ceiling removed equally;
record stop/length reasons and exact greedy reproduction. Parse only final JSON,
with thinking content separated at the native closing delimiter. No unfinished
thinking counted as an answer. Single sample per cell,24 responses,no retries.
This separates mode effects under matched sampling but does not establish broad
causality or quantify run-to-run variance. No greedy thinking arm: bundled model
card warns against it. Model-card nonthinking recommendation0.7/0.8 differs from
the matched sampler; this design prioritizes isolating mode under one sampler.

Audit actual rendered prompt,encoding roundtrip and token IDs against source
unquantized tokenizer. Verify all converted model hashes. Inspect runtime source
for cache/detokenization errors. This does not prove quantization is lossless or
exclude all runtime issues. Same11GiB MLX,8GiB RSS,128MiB new swap,one GPU process,
20minute cap. No weights changed,reserved-test access,training or automatic sweep.
