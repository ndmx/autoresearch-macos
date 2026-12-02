# Host-managed tracker: implemented, but model interpretation still fails

September28,2026. [Frozen protocol](GUIDED_TRACKER_PROTOCOL.md),
[run](records/guided-tracker-v1.json), [metrics](records/guided-tracker-v1-results.json).

## Implementation

[`scripts/guided_tracker.py`](../scripts/guided_tracker.py) provides
`run_guided(task, generate, toolbox)`. The host initializes the entity lists,
builds legal structured event candidates from the current simulator state,
shuffles them without using reference labels, and asks the model to select one
for each sentence. Strict validation rejects malformed or out-of-range choices.
Each accepted event is applied through the existing tool; the final object
location comes directly from the resulting simulator state.

The model no longer handles init/apply/query sequencing or final-answer formatting.
Its remaining job is sentence interpretation and a small choice response. Entity
lists, sentence boundaries and the queried object must be supplied as structured
input. This is a hybrid system, not a model trained to track or reason.

Public task shape:

```json
{"people":["Alex"],"rooms":["hall","garden"],"objects":["key"],"sentences":["Alex moves to the hall.","The key is in the hall.","Alex picks up the key.","Alex moves to the garden."],"question_object":"key"}
```

`generate(messages)` is a backend callback returning a JSON choice string. Use a
fresh Toolbox session per task,allowing only world_state. Reference events and
expected answers are rejected as input fields. Invalid choices stop the task with
no final answer; any earlier validated prefix remains in that isolated session.
Legality alone cannot establish that an event faithfully represents the sentence.
A legal but semantically wrong event can therefore corrupt the inferred state.

## Actual model test

20 fresh stories,165 total story events,matched generic tracker-only and guided
workflows. Original local four-bit Qwen3-1.7B,nonthinking greedy generation. Generic
workflow4/20 correct final rooms; guided0/20 completed correctly. All20 guided
worlds initialized successfully, then each episode stopped on an invalid choice
response. Of25 choices accepted before stopping,only9 matched reference events.
All-event sequence accuracy0/20; including unprocessed events,9/165 correctly
processed. Report the stopping behavior rather than treating unprocessed events
as observed semantic mistakes.

Examples from preserved traces:

- `guided-tracker-00`: first event correctly selected. Next output was
  `{"choice":"0"}` instead of an integer choice; the correct option was9,so
  accepting a numeric string alone would not have fixed the interpretation.
- `guided-tracker-01`: for “Niko moves to the lounge,” the model chose an initial
  scarf placement. That event was legal,but did not match the sentence. Its next
  output was malformed JSON.

The predeclared usability gate failed. The initialization problem is removed by
code; reliable model interpretation is not established. Do not promote this
workflow or describe0/20 as an accuracy improvement because it stops safely.
Constrained decoding might remove response-format failures,but9/25 event fidelity
shows that this alone would not establish correct interpretation. No further
prompt tuning,automatic reruns,training or promotion was performed.

Median generic latency2.226s/119.5tokens versus guided0.778s/14tokens. Guided
latency is lower because it fails early,not because successful tracking is faster.
Run `guided-tracker-20260928T180011Z`,62.41s,peak active1.772GiB,RSS1.319GiB,zero
new swap.32 focused software tests pass:18 tool,8 simulator,6 guided workflow.
Tests include correct stub interpretation,invalid-choice rejection,no-match stop,
reference-label exclusion and preserving a deliberately wrong legal choice.
They validate software behavior,not model accuracy. Run/source/data hashes checked.

## Next decision

Pause claims of autonomous tracking improvement. Keep this host-managed wrapper
as reusable tested infrastructure. Before more training or prompt variants,
verify the interpreter independently on a small task-appropriate baseline,
including the model's native thinking mode or another validated interpreter.
Use new evaluation cases; do not recycle this suite as training data. No such
follow-up has been launched. Original reserved tests untouched; weights unchanged.

## Subsequent inference-mode diagnosis

[Mode replay](TRACKER_DIAGNOSTIC_RESULTS.md) found8/8 correct with native thinking
versus1/8 nonthinking on identical selected movement-choice prompts. These earlier
results describe their nonthinking workflow,not the model's maximum capability.
Full-story thinking-mode reliability remains unmeasured.
