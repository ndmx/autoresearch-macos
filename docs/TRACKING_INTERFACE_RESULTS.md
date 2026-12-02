# Tracker interface correction: results and remaining limitation

September28,2026. [Protocol](TRACKING_INTERFACE_PROTOCOL.md),
[run record](records/tracking-interface-v2.json),
[results](records/tracking-interface-v2-results.json).

Changed the model-facing `world_state` catalog in `scripts/model_tools.py`:
explicit init/apply/query argument contracts, person/object/room event semantics,
initialization order, atomic-batch behavior, exact-name guidance, a complete
carry/drop example, and instructions for reading the queried location. Engine,
validation and state persistence are unchanged. Existing callers remain compatible.
The direct CLI exposes the revised catalog; model use can be restricted with
`run_tool_agent.py --allowed world_state --prompt '...'` using the pinned MLX
command in [the tool guide](MODEL_TOOLS.md). This is a diagnostic mode, not a
validated autonomous tracking workflow.

Tested20 fresh stories twice: original description with only tracker available,
then revised description with only tracker available. Same parent,nonthinking,
greedy generation,matched prompts/budgets. Names and objects are disjoint from
the example. No model was given reference event labels.

| Measure | Original tracker-only | Revised tracker-only |
| --- | ---: | ---: |
| Correct final room | 3/20 | 3/20 |
| Successful tool calls | 0/20 | 0/20 |
| Invalid calls | 20 | 20 |
| Median latency | 0.884s | 2.162s |
| Median generated tokens | 47 | 119.5 |

Two fixes and two regressions. The usability gate failed. Correct final rooms
were unsupported model answers after failed calls, not successful simulator use.
This result does not establish that restricting tool selection helps, and cannot
be compared causally against the different earlier20-story multi-tool set.

Trace inspection: original description led to `query` with placeholder argument
strings before initialization. Revised description led to `apply` before init;
in the first story it also copied `rope` from the worked example instead of the
story's object. Tool correctly rejected the uninitialized application. Model
then returned a room instead of repairing its request. Extra instructions alone
did not resolve procedural compliance. Do not claim the model-use problem fixed
or promote this revised description as an accuracy improvement.

Software verification: all20 fresh stories replay correctly through the public
tool wrapper using supplied structured events; documented example executes and
produces the expected dropped-object location.29 tests pass:18 existing tool,
8 simulator,3 new interface tests. These establish deterministic behavior and
contract consistency, not learned extraction or autonomous tool use.

Run `tracking-interface-20260928T175453Z`,40 episodes,62.66s. Peak active1.765GiB,
RSS1.321GiB,no new swap. Frozen source/protocol/tasks and completed-run hashes
verified. No weights changed, reserved-test access or pending GPU job. Existing
completed snapshots untouched; all new cases are development-only.

Next engineering direction: a host-managed tracking workflow that initializes
entities explicitly, asks the model for a narrowly scoped event representation,
and validates each step before advancing. Do not silently answer from the known
reference events. If implemented, test that separately and label simulator
answers as such. This workflow has not been implemented or evaluated here.

## Subsequent inference-mode diagnosis

[Mode replay](TRACKER_DIAGNOSTIC_RESULTS.md) found8/8 correct with native thinking
versus1/8 nonthinking on identical selected movement-choice prompts. These earlier
results describe their nonthinking workflow,not the model's maximum capability.
Full-story thinking-mode reliability remains unmeasured.
