# Critic retry with user-authorized11GiB driver cap

September27,2026. User explicitly requests11GiB cap and retry. Prior6GiB stopped
runs remain immutable. Reuse completed16 cache-cleaned drafts, their scores, and
frozen cases. Rerun all16 critics then all16 revisions in separate processes, same
SmolLM2-1.7B FP16 weights, exact same prompts and greedy token limits192/96.
No additional draft generation or output selection. This is continuation of the
same development experiment, not an independent fresh test.

Only resource cap changes:11GiB driver, retaining8GiB peak RSS,128MiB new swap,
15min per process. One model at a time; sample before/after per-generation cache
cleanup. Sampled guards may overshoot within a generation. Stop on failure; no
further automatic retries. Original final test closed; no training/default changes.

Review all drafts, critiques and revisions. State-compatible allows partial goal
progress; full-plan requires all correct actors/actions/order and no extra actions.
Readable requires coherent complete continuation. Critic valid issues and false
accusations recorded separately, along with fixes and damaged correct drafts.
Single unblinded Codex review; no independent judge claim. Do not credit fallback.

Original gates retained: full-plan >=12/16 and gain>=4, no decrease in state-compatible
or readable counts, at most1 initially plan-correct draft damaged. Compare pipeline
with one-call writer only; no equal-compute retry control, no broad causal claim.
Weight/manifests/data/source/prompt/output hashes verified. Original prediction:
some fixes, still unreliable. Finish all output review before reporting efficacy.

## Outcome: swap-growth guard stopped run

Critic produced5 reviews; no revisions started. Peak driver8.8259GiB remained below
11GiB, but system swap increased2223.31MiB (2.171GiB) from2089.38MiB baseline.
Peak RSS2.556GiB. Limits sampled after generation; swap crossed128MiB within fifth
call. This is a guard stop, not Metal OOM. System-wide swap cannot be exclusively
attributed to the process, but shows this workload was not comfortably running in
the observed system state. No further retry, limit raise or model change.

Four correct approvals and one false PASS. On the notebook-beside-bag example, critic
misses erroneous retrieval from bag in bedroom, invents ownership, demands wrong
actor move bag, and contradicts PASS with error lists. First3 outputs exactly match
previous attempt. All5 reviewed; no claim about repair efficacy without revisions.
No training/default changes. All artifact/dependency hashes verified; failed stage
has no post-run weight fingerprint.9 tracker tests pass and scripts compile.

[Decision](records/critic-writer-11gib-decision.json),
[review](records/critic-writer-11gib-review.json), [samples](CRITIC_WRITER_11GIB_SAMPLES.md).
Earlier stopped runs and completed drafts remain unchanged. No active jobs/review.
Next possible step: separately define shorter critic output and a memory smoke test.
