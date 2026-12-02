# Fresh4096-token full-story validation

Completed September28,2026. [Frozen protocol](NATIVE_TRACKER_4K_PROTOCOL.md),
[run](records/native-tracker-4k-v1.json),
[verified metrics and mismatches](records/native-tracker-4k-v1-results.json).
Run `native-tracker-4k-20260928T184753Z`.

## Outcome

| Measure | Result |
| --- | ---: |
| Correct final queried locations | 18/20 |
| Completely correct event sequences | 12/20 |
| Correct accepted events | 154/163 |
| Correctly processed / scheduled events | 154/165 |
| Response-length failures | 0 |
| Completed with wrong final room | 1 |
| Stopped with no matching event | 1 |
| Median generated tokens/story | 6665 |
| Median latency/story | 58.826s |

The final-answer target18/20 was met,but the combined reliability gate failed:
at least18/20 exact event sequences were also required. Six stories returned the
correct queried location despite another incorrect world update. A correct answer
is insufficient evidence that the entire world state was tracked correctly.

No case hit the new4096token response limit. This is consistent with the previous
eight-event replay,but these20stories differ from the prior2048token full-story
set. Do not describe18/20 versus10/20 as a matched causal estimate of budget effect.
The controlled timeout replay supplied that narrower evidence. No weights changed.

## Event fidelity

| Expected action | Scheduled | Processed | Correct |
| --- | ---: | ---: | ---: |
| move | 85 | 84 | 80 |
| place | 40 | 40 | 35 |
| pick_up | 30 | 29 | 29 |
| drop | 10 | 10 | 10 |

Nine accepted events were wrong. Field differences overlap:7wrong targets,
3wrong subjects,1wrong action. Most errors concern which person/object/room the
sentence names. The154/163conditional figure excludes two unprocessed events;
report full sequences and scheduled-event counts alongside it.

Examples,all preserved in raw traces:

- Story00 moved Bruno instead of Niko after the queried object had been dropped.
  The queried object stayed in the right room despite the wrong person's movement.
- Stories01/02/05 placed a different,nonqueried object in the wrong room;final
  answers hid these errors.
- Story03 placed the token in the wrong room and selected a wrong-room movement.
  A later intended pickup was therefore absent from the legal candidates. The
  model returned no matching event;the host stopped without repairing the world.
- Story09 moved Milo instead of Bruno,leaving the carried queried object in the
  wrong room. This was the one completed incorrect final answer.
- Story16 selected a person's movement instead of initial token placement;the
  queried object happened not to be the token.

## Decision

Retain4096 as the tested native-thinking allowance for this workflow. It supports
completion here,but does not make interpretation reliable. Do not increase tokens
again by default:there were no response-length failures to address in this run.
Do not promote the system as a reliable general tracker or claim weight learning.

Next focus:preserving action,subject and target exactly when converting each
sentence into an event. Inspect the recorded field mismatches before choosing
between improving extraction representation and training. Legal-event checking
alone cannot detect a wrong but legal room/person. Any new method needs fresh
cases and event-fidelity checks;no such follow-up was launched here.

Limits:20synthetic stories,four abstract patterns,provided entities and sentence
boundaries,single sampler seed and one candidate ordering per state. Native model
interprets sentences;host simulator tracks selected events and computes answers.
This is a hybrid system,not a model learning tracking from this evaluation.

## Verification and resources

20episodes,1173.09s(19.55minutes),132600generated tokens. Peak active1.591GiB,
live+cache1.381GiB,RSS1.320GiB,zero new swap. No resource-cap violations. Parent
model hashes unchanged,no adapters/training,reserved-test access or pending job.

37 focused tests passed:18tool,8simulator,6guided,5native/dataset/report checks.
Reporter independently recomputed all20 final answers,event accuracy and sequence
scores from traces,with a field-by-field mismatch record. Source/protocol/data/run
hashes and documentation links verified. All artifacts local/uncommitted;previous
snapshots unchanged. Do not put these development stories/groups into training.
