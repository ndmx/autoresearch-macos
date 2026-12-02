# Direct event extraction and rejection-only validation

September 28, 2026. All seven evaluation phases completed. All predeclared gates passed. Keep this
adapter as a candidate for the controlled-grammar tracking workflow, without
replacing the general-purpose parent or merging weights.

The user approved three changes: direct action/subject/target JSON; validation
against the controlled sentence before changing world state; and a fresh small
adapter if development errors remained. [Protocol](DIRECT_EVENTS_PROTOCOL.md)
was frozen before results. The native-thinking parent scored 28/32 on development,
triggering the predeclared training step.

The pilot trained 1,605,632 LoRA parameters over one pass of 256 checked extraction
examples and 32 training-origin prose examples (72 updates, 141 seconds). Base
weights stayed unchanged; adapter weights changed and saved tensors reloaded
exactly. Peak active training memory was 1.385 GiB, peak RSS 1.426 GiB, no new swap.
No training example was truncated. Training extraction names, rooms and objects
are disjoint from evaluation extraction vocabulary. The prose mixture is not
claimed to exclude every evaluation word.

On 64 paired heldout event prompts, parent60/64 versus adapter64/64: four fixes,
zero regressions. Parent generated29,890tokens in268.47s; adapter3,162tokens in45.51s.
These are raw model JSON accuracy scores; validator rejection does not count as
model correctness. 

| Paired check | Original Qwen3-1.7B parent | Same parent + adapter |
| --- | ---: | ---: |
| Exact heldout events | 60/64 | 64/64 |
| Complete correct story event sequences and answers | 6/20 | 20/20 |
| Objective preservation probes | 6/6 | 6/6 |
| Prose review | 2 coherent samples | 2 coherent samples; no obvious degradation |

The adapter produced all165story events correctly. Parent applied87correct events
before its stops:5malformed outputs and9sentence mismatches;6stories completed.
Every applied event in both arms matches the reference prefix. Rejection prevents
corruption but is counted as a failed story. Four event fixes and14story fixes,
zero observed regressions. All scores, run hashes, helper snapshots and data hashes
were independently rechecked by `scripts/report_direct_events.py`.

Story times: parent483.79s,adapter109.02s. Token totals:55,337versus8,171. Parent
stopped early on14stories, so these totals are not equal numbers of extracted events.
Both arms use the same sentences, native thinking, sampling seed/settings and
4096-token response limit. Earlier numbered-choice20-story results used a different
set and interface; they are not a paired estimate of the direct-output change.

Preservation is deliberately limited: six simple arithmetic/instruction tasks and
manual unblinded review of two prose prompts. The glove return is implied in the
adapter prose; the rainy walk adds a warm-tea detail. No obvious degradation was
observed, but eight prompts cannot establish broad language preservation.

[Verified metrics and run IDs](records/direct-events-results.json),
[manual prose review](records/direct-events-prose-review.json),
[training record](records/direct-events-training-pilot.json).
Adapter: `runs/direct-events-pilot-20260928T192203Z/adapter`; SHA256:
`239c48b537946eddb36acbe2a1187342f6ce74c59d3720ac1815cbaead17f8aa`.

66 relevant tests pass (22tools,38tracker,6direct-event). The first broad tracker
check used system Python without torch; rerunning in the project environment
passed all38. No full-repository-suite claim. Peak evaluation active memory1.286GiB,
max RSS across training/evaluation1.426GiB,no new swap. All caps respected.

All three requested improvements are implemented and measured. No pending jobs,
weight merge,commit,push or automatic additional training. Data and adapter are
ignored local artifacts and are not backed up by Git.

The validator is a deterministic parser for exactly four controlled sentence forms.
It rejects mismatches, malformed events and unsupported wording. It never supplies
a corrected event or silently substitutes an answer. It could directly solve this
restricted grammar; its checks are not evidence of learned reasoning. Final story
locations come from the simulator after validated model events. Synthetic training
rationales restate checked event fields; they are not teacher-model reasoning.

These tests concern controlled wording and a small number of event patterns. They
do not establish open-ended language understanding or general reasoning gains.
The original reserved final and confirmation suites were not used.

Final verification:66tests passed together in the project environment;303local
links across the touched guidance/result documents resolve. A separate raw-output
audit verified native final extraction, parsed events, guard rejections and answers
for all442generations across7evaluation phases. No GPU jobs remain.
