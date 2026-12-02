# Explicit caller modes — results

September 29, 2026. **Useful gains on complete requests, but ambiguity remains
unreliable.** The opt-in interface is implemented. It does not replace the original
default or pass the full acceptance gate. No weights were changed.

[Usage](EXPLICIT_MODES_USAGE.md), [frozen protocol](EXPLICIT_MODES_PROTOCOL.md),
[metrics](records/explicit-modes-results.json), [audit](records/explicit-modes-audit.json),
[software tests](records/explicit-modes-tests.json).

## Fresh paired comparison

All three arms received the same 40 new questions and bound history contexts.
Explicit mode additionally uses the caller's choice of ordinary/tool mode and
calculator/history. This is a user-assisted system comparison, not evidence of
improved autonomous routing or a newly trained model. Scores from earlier suites
are not directly comparable because their questions differed.

| Check | Original loop | Trained loop | Explicit modes |
|---|---:|---:|---:|
| All fresh requests | 17/40 | 31/40 | 33/40 |
| Complete requests | 15/32 | 30/32 | 32/32 |
| Arithmetic | 5/8 | 8/8 | 8/8 |
| History | 2/16 | 15/16 | 16/16 |
| Ordinary copying | 8/8 | 7/8 | 8/8 |
| Ambiguous requests | 2/8 | 1/8 | 1/8 |
| Exact first tool/arguments | 2/24 | 24/24 | 24/24 |
| Legacy extraction | 64/64 | 63/64 | 64/64 |
| Legacy objective language | 6/6 | 5/6 | 6/6 |

Explicit modes fixed two fresh errors without introducing a new error relative
to the trained loop. On one history question, the trained model received unknown
but named a previous holder; exact host rendering returned unknown. On one copying
request, the trained model invented an unsupported text tool; the original adapter
answered directly in ordinary mode. The 72 legacy generations, including both
prose probes, were identical to the original. These endpoints deliberately use
the original adapter and do not test automatic task routing.

The complete-request, net-gain, preservation and prose gates pass. Total accuracy
and ambiguity gates fail. Therefore no default replacement or broad reliability
claim is warranted. The 32/32 result is a small, controlled held-out result, not
a guarantee on arbitrary wording, tools, or stories.

## Remaining failures

Of eight ambiguous requests, one asked the correct clarification question.
Four produced invalid proposals and were blocked: two guessed answer objects in
tool mode and two plain-prose requests for an operation instead of the required
structured response. Another call used undeclared entity `it` and was rejected.
Two more silently queried the current state when the requested past step was
unspecified. Both returned real tool values for the wrong temporal question.

Required-field checks can ask for missing fields in proposed arguments, and their
software tests pass. No proposal in this evaluation activated that branch. A
model can instead invent a value or omit an optional historical step; ordinary
schema validation cannot detect that semantic error. Do not interpret valid JSON
or a successful tool call as proof that the request was understood.

## Implementation and attribution

`explicit_modes.py` accepts an explicit request contract. Ordinary mode sends a
normal user prompt to the original adapter. Tool mode sends the existing tool
prompt to the trained adapter, requires the caller-selected tool, validates the
proposal and renders the actual tool value. No autonomous router, retries,
fallback solver, generated-answer paraphrase, training or adapter merging.

Every explicit request used one model generation and at most one tool execution.
The same base is shared by two verified adapter sets. All 32 specialist proposals
(including ambiguous cases) exactly matched the first trained-loop generations.
Consequently the gains come from caller-selected dispatch, original-adapter
ordinary answers and host rendering, not changed specialist behavior.

History journals are gold simulator fixtures, not model-extracted stories. The
16 history labels were independently derived from World state/pickup sequences
and checked against the tool before GPU inference. Held returns a person; known
loose objects return unheld; unobserved facts return unknown. No label correction
was needed in this experiment. New questions do not overlap prior tool training
or either previous evaluation suite.

## Resources and verification

Fresh-request inference time: original 118.6 s, trained 51.8 s, explicit 34.8 s.
Generated tokens: 9,723 / 2,087 / 1,908 respectively. These are single-run local
measurements, not a latency guarantee. Explicit mode peaked at 1.800 GiB MLX;
all arms stayed below 2.000 GiB MLX and 1.322 GiB RSS, with no new system swap.
The three GPU processes ran serially and completed within the fixed bounds.

114 focused CPU tests passed. Read-only audit verified 336 cases, 367 generations,
58 replayed tool calls, 27 data files, 16 independent history references, 72 exact
legacy-generation matches, 32 exact specialist-generation matches and unchanged
adapter hashes. The explicit host rendered 26 values: 24 complete tool requests
plus the two incorrectly timed ambiguous requests described above.

Runs: `explicit-modes-baseline-20260929T164753Z`,
`explicit-modes-trained-20260929T165102Z`,
`explicit-modes-explicit-20260929T165310Z` under `runs/`.
No pending jobs, commits, pushes, weight changes or original reserved-test access.
Ignored local datasets and weights still need separate backup.

## Next concrete step

Make missing information explicit in the caller interface: require an operation
for calculations and an entity plus current/after/before time choice for history.
Measure that structured interface separately on fresh incomplete requests. Such
validation would be a host guarantee, not evidence the model learned ambiguity
resolution. No additional training or candidate run is authorized by this completed
protocol; keep the current mode opt-in and its limitations visible.
