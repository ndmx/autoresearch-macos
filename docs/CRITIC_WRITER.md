# Frozen writer → critic → revision experiment

September27,2026, protocol fixed before generation. Hypothesis: same-model criticism
can catch visible errors but shared blind spots may limit net benefit.

Original local SmolLM2-1.7B-Instruct, FP16, no adapter/training. Sixteen new exact
stories (new entity combinations; familiar four rule families/templates). Original
final test unopened. Three independent chat contexts, sequential fresh processes:
draft, critic, revision. Same weights act in different roles, not independent training.
No writer hidden activations or private reasoning available to critic. Critic sees
story, verified state, verified action plan and draft, then returns PASS or specific
errors. Writer receives this feedback once, with original authoritative facts/plan,
and revises all16 drafts. No retry, prompt sweep or best-of selection.

Greedy native chat: draft/revision max96 tokens, critic max192. 48 generations total.
Critic feedback is a fallible suggestion, never authoritative state. Deterministic
closed-grammar checker recorded for draft/revision; unsupported paraphrases can fail.
Fallback correctness never counts toward model scores.

Review all48 outputs manually in a single unblinded Codex review. Score draft/revision
state-compatible goal progress (may be partial), readable complete continuation, and
strict full-plan compliance (all actions, correct actors/order, no extra actions).
Separately record valid criticism, false accusations, repairs and damage to initially
correct drafts. A verdict alone is not correctness proof.

Advance only if revised full-plan score >=12/16 and improves by>=4, state/readability
do not decrease, and at most1 initially plan-correct case is damaged. Otherwise retain
current defaults. No causal claim that criticism beats an equally costly fresh retry:
this compares the entire two-extra-call pipeline with one-call baseline only.

One loaded model at a time;6GiB driver/8GiB peak RSS/128MiB swap-growth caps,15min
per process. Sample after load and every generation (not a hard allocation limit).
Stop on any failure. Record timings, prompts, tokens, manifests, weights and artifact
hashes. No further training or model promotion without completed review.

## Resource failure and prospective recovery amendment

Initial draft process stopped after12 generated drafts at6.055GiB driver; RSS3.115GiB,
zero swap growth. Critic/revision were not started. Failed record and snapshot are
preserved. Driver accumulation with flat RSS suggests allocator/cache contribution;
this is a hypothesis, not a proven allocation diagnosis. Initial drafts are excluded
from comparison and retained for audit, not selection.

One new explicitly bounded resource-recovery run uses `eval_critic_writer_cache.py`.
Same frozen cases/prompts/weights/decoding and caps. Empty unused MPS cache after
load and after every generation, sampling before AND after cleanup so crossings
are not hidden. Separate cache-prefixed records preserve failed evidence. No content
retry or selection. If recovery fails, stop with no further attempt. This amendment
is fixed before recovery outputs; it changes resource management only.

## Recorded outcome: resource stop, no efficacy conclusion

User prediction: some fixes, but still unreliable. Recovery completed16 drafts at
5.672GiB driver and3.543GiB peak RSS; first12 exactly reproduce failed initial run.
Critic failed after3 reviews at6.151GiB driver/3.543GiB RSS. All stages zero new swap.
The recovery was stopped with no further attempts and no revision stage. This was
our sampled resource guard, not a Metal allocation exception. Longer critic inputs
may contribute, but exact allocator cause is not established.

All31 generated messages reviewed (12 repeated initial drafts,16 recovered drafts,
3 critiques). Draft state-compatible10/16, readable13/16, strict full-plan8/16. These
are baseline results, not improvements. Three critiques correctly approve three
already-correct supply drafts; no error-detection/repair conclusion can be drawn.
Do not infer all critic outputs would be correct, or treat absent revisions as failures.
No promotion, prompt tuning, training or default changes. No jobs/review pending.

[Review](records/critic-writer-review.json), [decision](records/critic-writer-decision.json),
[all unique generated text](CRITIC_WRITER_SAMPLES.md). Manifests and snapshot hashes
verified; completed draft weight fingerprints unchanged. Failed stages do not reach
post-run weight fingerprint. Nine existing guard tests and script compilation pass.
Next possible work is a short-output critic memory smoke protocol, separately defined
before another comparison. Current run is closed; no automatic retries or cap raises.
