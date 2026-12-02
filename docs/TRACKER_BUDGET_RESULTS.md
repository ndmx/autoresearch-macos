# Doubling the response budget: eight-event diagnosis

Completed September28,2026. [Protocol](TRACKER_BUDGET_PROTOCOL.md),
[run record](records/tracker-budget-diagnostic-v1.json),
[metrics](records/tracker-budget-diagnostic-v1-results.json).

All8 previously truncated event responses finished under4096tokens.6 chose the
correct event;2 chose the wrong room. All8 new outputs begin with the entire
original2048token output. Prompts,candidate menus,model,sampling and seed remained
unchanged;only the response cap and accommodating context guard increased.
All correct options were present. The predeclared≥5/8 diagnostic gate passed.

| Measure | Result |
| --- | ---: |
| Finished responses | 8/8 |
| Correct event choices | 6/8 |
| Exact original output prefix retained | 8/8 |
| New token-limit failures | 0/8 |
| Tokens to completion | 2141–3959 |
| Median tokens | 2551.5 |
| Median full replay latency | 22.868s |
| Median extra time after token2048 | 4.821s |

The timing after2048 is measured within the same longer replay,not by subtracting
noisy separate-run latencies. Actual diagnostic compute includes replaying the
original prefix; it did not resume a cached unfinished run.

Incorrect cases:

- Story04, “Esme moves to the cellar”: selected Esme moving to the attic.
- Story12, “The scarf is in the cellar”: selected initial scarf placement in studio.

Thus a short budget explains several unfinished decisions,but it is not the only
failure cause. The two incorrect answers show that completing reasoning does not
guarantee faithfully selecting the room. No further budgets or retries were tried.

**These are repaired isolated decisions,not repaired full stories.** The prior
whole-story result remains10/20. Later events could still fail after a repaired
step; do not claim16/20 or18/20. This reuses selected development failures and
cannot establish generalization or a fresh accuracy estimate.

Decision: a separate full-story evaluation with a4096token per-event allowance
is justified. Keep native thinking,strict final JSON validation and event-fidelity
scoring. Allow extra tokens only when needed (generation already stops on EOS).
Use fresh stories and enough context/total-story budget; preserve this diagnostic.
No follow-up run,training or default promotion launched here.

Run `tracker-budget-20260928T183940Z`,192.48s,peak active1.587GiB,RSS1.324GiB,
zero new swap. Same resource caps. Model and tokenizer hashes checked;all16 prompt
variants matched original tokenizer IDs and encode/render roundtrip. Completed
run/source/protocol/cases hashes verified. No weights changed,reserved-test access,
pending GPU job,commits or pushes. Results remain local and uncommitted.

## Subsequent fresh-story validation

[Full-story4K test](NATIVE_TRACKER_4K_RESULTS.md) is complete:18/20correct final
rooms,12/20entirely correct event sequences,zero timeouts. The response budget
supports completion,but remaining event-field errors fail the reliability gate.
