# Tool comparison v1 results

Completed September 28, 2026. [Frozen protocol](TOOL_COMPARISON.md),
[run record](records/tool-comparison-v1.json),
[paired metrics](records/tool-comparison-v1-results.json).
Run: `runs/tool-comparison-20260928T174628Z/run.json`.
All140 episodes completed in209.1seconds. No weights changed.

## Primary results

Numbers require a correct answer in the frozen JSON format; failures remain in
the denominator. Route accuracy here is end-to-end protocol success, not a pure
measure of route reasoning.

| Category /20 | Model alone | Tools available | Checker-only |
| --- | ---: | ---: | ---: |
| Arithmetic | 0 | 20 | — |
| Object tracking | 5 | 0 | — |
| Routes | 0 | 0 | 4 |

Only arithmetic passed the predeclared integration gate (18/20, net gain≥2,
regressions≤1). Calculator:20 fixes,zero regressions,20 correct calls,no invalid
calls. Median latency0.255→0.893seconds; generated tokens9→36.

Tracking:five regressions,no fixes. The model never selected `world_state`.
It made56 route calls and one calculator call; all57 failed validation. Eighteen
episodes exhausted the three-call budget,one failed JSON,one returned an incorrect
room. Median latency0.264→2.601seconds; tokens7→134.5. This measures failure of
selection under the current descriptions, not failure of the underlying simulator.
The world tool's compact catalog also omits detailed event semantics/examples;
this test cannot isolate model capability from interface quality.

Route tools:19 malformed-JSON episodes and one budget exhaustion. Sixteen episodes
successfully invoked a relevant tool at least once;28 calls,4 invalid. Median
latency2.584seconds versus1.021 alone; tokens172 versus97. The alone route arm had
no accepted final-answer object:9 malformed outputs,7 attempted calls with no
available tools,4 response-length failures. Its0/20 must not be described as proof
that the model cannot solve any route problems.

Checker-only:4 correct final answers,zero correct answers with matching successful
final checks. Of8 episodes receiving an actual path rejection,2 ended with correct
answers; those were not checked afterward. Thirty of39 calls were invalid,
including attempts to use host-disabled solving. All20 returned final JSON.
Median2.105seconds,104tokens. Correct guesses do not establish reliable repair.

## Trace review

- `route-00/tools`: tool supplied shortest path A1,A3,A5; model replied
  `answer: A1,A3,A5`. Correct route content, invalid protocol. This and similar
  failures remain failures under frozen scoring; no post-hoc parser rescue.
- `route-00/checker`: checker rejected the long path; model requested disabled
  solver mode, then gave the correct short path without checking it.
- `route-07/checker`: model sent a reduced graph containing only the proposed
  route. The checker correctly accepted shortestness **for that supplied graph**,
  but the final answer was wrong for the original task. A successful tool response
  does not guarantee faithful task arguments. Bind canonical graph inputs in host
  code when evaluating repair, rather than trusting repeated model transcription.
- `tracking-00/tools`: model treated object movement as a route problem, supplied
  malformed edge lists, and repeated the error until its budget expired.
- `arithmetic-00/alone`: returned190000 instead of21803; tool arm passed the exact
  expression `(188+27)*102-127` and returned the calculator's21803.

Full traces include all140 episodes. This review inspected the route call/status
summaries and representative complete traces; it does not silently regrade them.

## Decision and limits

Retain calculator assistance as a useful system capability. Do not promote the
current general tool-selection loop or claim reliable checker-driven thinking.
User's prediction that both become reliable was not supported in this pilot.

Next recommendation: repair the interface before training. Use explicit typed
operation schemas/examples, bind original graph data to the checker session, and
provide a narrow task-specific tool menu. Validate those changes with a separate
fresh evaluation; retain v1 unchanged. This separates protocol/selection mistakes
from actual repair reasoning. If correct tool arguments still lead to failed
repairs, a separately audited training curriculum would then target that skill.
No interface revision, adapter training or workbench promotion was launched here.

This run used greedy **nonthinking** generation and narrow synthetic tasks, with
three calls available only to tool arms. It does not compare against native
thinking mode or equal compute, and does not measure general intelligence. Tool
arithmetic is deterministic offloading, not an improvement to model weights.
There are only20 examples per category and four tracking event patterns. Only
three of the six tools were in this comparison; retrieval and memory need their
own task-appropriate evaluation.

Peak MLX active1.760GiB, live+cache1.116GiB,RSS1.319GiB,zero new system swap.
22 focused tests pass (18 tool tests,4 dataset/scorer tests). Frozen source,
protocol and data hashes stayed unchanged throughout inference; completed run hash
and all140 stored correctness flags were independently rechecked by the reporter.
The preliminary source freeze received a trace-preservation instrumentation fix
before model launch; final frozen hashes match the complete run. Reserved original
final/confirmation sets untouched. Keep this development suite and related story/
graph groups out of training. Everything remains local and uncommitted.

## Subsequent inference-mode diagnosis

[Mode replay](TRACKER_DIAGNOSTIC_RESULTS.md) found8/8 correct with native thinking
versus1/8 nonthinking on identical selected movement-choice prompts. These earlier
results describe their nonthinking workflow,not the model's maximum capability.
Full-story thinking-mode reliability remains unmeasured.
