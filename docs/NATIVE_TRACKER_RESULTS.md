# Native-thinking full-story tracker results

Completed September28,2026. [Frozen protocol](NATIVE_TRACKER_PROTOCOL.md),
[run record](records/native-tracker-v1.json),
[verified metrics](records/native-tracker-v1-results.json).
Run `native-tracker-20260928T182148Z`.

## Outcome

Thinking improves this guided workflow substantially,but fails the predeclared
18/20 reliability gate. Same20 fresh stories,same sampler and budgets,mode toggle
only. Each arm encounters165 scheduled events; incomplete stories remain failures.

| Metric | Nonthinking | Native thinking |
| --- | ---: | ---: |
| Correct final locations | 0/20 | 10/20 |
| Entirely correct event sequences | 0/20 | 10/20 |
| Correct accepted events | 14/32 | 103/107 |
| Correctly processed / all scheduled events | 14/165 | 103/165 |
| Invalid-choice story stops | 20 | 0 |
| Token-limit story stops | 0 | 8 |
| No-matching-event story stops | 0 | 1 |
| Completed but incorrect stories | 0 | 1 |
| Median tokens per scheduled story | 10.5 | 4365 |
| Median seconds per scheduled story | 0.747 | 38.618 |

Ten paired fixes,no regressions. The10 correct final answers all came from exact
correct event sequences. The103/107 accepted-event figure excludes unprocessed
steps and is selection-biased:do not present it as96% end-to-end reliability.
Nonthinking is faster because it fails early; it is not faster successful tracking.
Thinking's correct-story median latency was42.04seconds.

## Event breakdown for thinking

| Expected action | Scheduled | Processed | Correct |
| --- | ---: | ---: | ---: |
| move | 85 | 62 | 60 |
| place | 40 | 25 | 25 |
| pick_up | 30 | 17 | 16 |
| drop | 10 | 3 | 2 |

Six of eight timeouts occurred on placement sentences; the other two were move
and drop. Responses were still generating reasoning at the2048token limit,not
complete final JSON accidentally discarded by the parser. This does not prove a
larger budget would produce correct answers. Some responses repeatedly reconsider
choices; no extra budget or retry was granted after results were seen.

## Inspected failures

- Story00 completed but swapped a person on one move,then selected the wrong
  object for pickup and drop. Legal-event checking did not establish semantic
  correctness. Final room was wrong.
- Story18 returned `{"choice":-1}` for “Milo moves to the attic.” The correct
  candidate was present. The host stopped without substituting the known event.
- Stories04,05,06,10,11,12,14,16 hit response length. The scorer retains correctly
  applied prefix events but counts each incomplete story as a failure.

All results retain raw generation text,exact prompts,choice menus,tool responses
and simulator states. Separate native thinking/final parsing neither repairs
malformed JSON nor supplies an answer. Reference events are used only for scoring.

## Interpretation and decision

The earlier movement-choice diagnosis transfers to a real improvement across
full stories,including placement,pickup and dropping,but not reliable completion.
The changed capability is inference behavior of the same model plus host-managed
tracking. No weights changed; the simulator still computes final locations.

Do not promote this as a reliable general tracker. Retain the successful native
mode configuration and preserve failures. Next investigate bounded completion of
placement choices and the remaining semantic errors before another training run.
Do not assume that extending reasoning indefinitely or repeating failed stopping
fine-tunes will help. No follow-up run was launched.

Limits:20 fresh controlled stories,four abstract patterns,two people/two objects,
provided entity lists and sentence segmentation,single seed. This is not a broad
natural-language or learned-tracking benchmark. Only one candidate menu ordering
per state/task was tested. Thinking consumes much more inference compute.

## Verification and resources

40 episodes,826.41seconds (13.77minutes). Peak active1.598GiB,live+cache1.302GiB,
RSS1.319GiB,no new swap. Stayed within11GiB MLX,8GiB RSS,128MiB swap and30minutes.
Hash-verified parent remained unchanged; no adapters loaded or training performed.

34 focused tests pass:18tool,8simulator,6guided,2native. Two additional reporter
tests verify applied-event recovery after budget failures (36 total). The reporter
independently recomputed all40 final scores,event counts and sequence correctness
from traces. Frozen data,source,protocol and completed-run hashes verified. No
original final/confirmation access,pending GPU jobs,commits or pushes. All cases
remain development-only and must not enter future training.

## Subsequent timeout diagnosis

[4096token replay](TRACKER_BUDGET_RESULTS.md) completed all8timed-out individual
decisions,6correct,with exact original prefixes. It did not finish the remaining
story events,so this whole-story result stays10/20.
