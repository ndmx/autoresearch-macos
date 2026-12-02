# Tracker interface v2 protocol

September28,2026, before inference. Change: replace shorthand tracker catalog
with explicit init/apply/query contracts, event semantics, atomic-batch guidance,
and a complete carry/drop example. Engine and dispatcher semantics unchanged.
Only world_state is exposed. Compare original versus revised descriptions on the
same20 fresh controlled stories (40 episodes). This isolates description quality
with tool selection held fixed; do not directly compare against the earlier
multi-tool20 stories as a causal estimate.

Seed928702, fresh names/rooms/objects, four event patterns, same distribution of
carry/drop/second-carrier/distraction problems. All expected labels constructed
from known patterns and simulator checked. No expected events or labels supplied
to the model. The example uses separate entities. Model must initialize and encode
events itself. Same original Qwen3-1.7B four-bit parent, nonthinking greedy mode,
seed42,512 tokens per response,2048 per episode,4096 context,three tool calls.
No parser repair, hidden model replacement, answer fallback, weight changes or
adaptive reruns. Exact room match after strip/lowercase. Record strict answer
accuracy, successful tracker calls, event fidelity, invalid calls, tokens/latency.
Revised arm passes provisional usability if at least18/20 correct,netgain≥2 over
old tracker-only and at most1 regression. A failed gate means remaining model-use
limitations must be reported, not treated as an engine failure.

Freeze data/code/protocol before launch. Preserve existing v1 snapshots unchanged.
Same guards:11GiB MLX active/cache,8GiB RSS,128MiB new swap,one GPU process,
30minute maximum. All fresh cases are development-only and excluded from training.
No original final or reserved confirmation access. No automatic follow-up training.
