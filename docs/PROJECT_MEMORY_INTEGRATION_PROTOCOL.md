# Project-memory integration: frozen pilot protocol

September 30, 2026. User authorized integration and comparison. No training.

## Hypothesis and comparison

The accepted frozen direct-event adapter on the existing quantized Qwen3-1.7B
base can translate a complete question into subject/key/valid-date/knowledge-date
arguments. Deterministic memory resolution may improve temporal answers and
citations versus the same model reading raw structured notes. Missing dates and
subjects may still cause invented arguments. The user was invited to predict
before inference; no reply is required to execute this bounded pilot.

Two arms, same weights and seed42 per question. Raw receives all structured claims
and must produce answer JSON. Memory receives only subject/key catalog, proposes
one tool call, and the host renders exact answer/citations from its result. Both
receive the same question and time semantics. Memory is an end-to-end system
comparison, not a claim that the model learned temporal reasoning. Raw notes here
means structured records, not original unstructured documents. No gold arguments
or answers enter prompts. No second model generation or repair/retry loop.

## Fixed authored data and scoring

Two fresh fictional notebooks (Cedar and Kestrel), 12 questions each. Four cases
each across corrected past, historical knowledge cutoff, actual ownership change,
conflict, unknown, and clarification. These are 24 authored cases built from two
shared timelines, not 24 independent worlds or a broad generalization benchmark.
Builder manually specifies expected values, citations and query arguments; it
cross-checks complete labels against the tool before inference. Source snapshots,
data, prompts, outputs, model identity and hashes are retained in a unique run.

Primary: exact status/value/alternatives plus exact active citation IDs, or correct
clarification field with a question and zero calls. Separately report answer-only,
citation accuracy (20 complete cases), exact query (memory arm), conflict accuracy,
clarification accuracy and unsupported value assertions. An unsupported assertion
is any returned value/alternative absent from the eligible gold values for that
question (including answering a deliberately ambiguous question). This is a
case-grounded metric, not a general hallucination detector. Invalid outputs and
resource/generation failures score incorrect; never remove them from denominators.

Acceptance for this narrow pilot: memory >=22/24 primary, >=2 net fixes versus raw,
zero new primary regressions, all4 conflicts, all4 clarifications, zero unsupported
assertions. Gates do not justify replacing existing model defaults. Integration is
available opt-in even if gates fail, with measured limitations documented.

## Budget, integrity and stopping

48 generations total, one per case/arm. Existing pinned runtime: MLX0.29.3,
mlx-lm0.28.3, transformers4.51.3, Python3.10. Existing ToolExtractor settings:
4096 response tokens, 8192 context ceiling, temperature0.6/top-p0.95/top-k20.
At most20 minutes after engine startup,11GiB MLX,8GiB RSS,128MiB swap growth.
One model loaded, sequential arms, no GPU parallelism, no training or downloads of
models/data. Alternate which arm runs first by case; reset seed for each generation.
No prompt changes, new candidate, retries or held-out failure training after
scoring. Stop resource failures and preserve partial outputs. Original reserved
tests and previous snapshots remain unopened/unchanged. Recheck weight identities
after completion. CPU contract tests and existing memory/history tests must pass
before inference. No full-repository/model-retention claim from these focused tests.
