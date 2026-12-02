# Combined frozen adapters — results

September 29, 2026. **Automatic combination failed its acceptance gates.**
Original default and both adapter files remain unchanged. The opt-in implementation
is available for inspection, not recommended as a replacement.

[Protocol](COMBINED_TOOLS_PROTOCOL.md),[usage](COMBINED_TOOLS_USAGE.md),
[corrected metrics](records/combined-tools-results.json),
[audit](records/combined-tools-audit.json),
[label correction](records/combined-tools-label-correction.json).

## Corrected fresh comparison

These40cases are different from the earlier32-case tool-learning pilot. All three
arms received identical questions/visible contexts and identical hidden journals.

| Check | Original | Tool-trained | Combined |
|---|---:|---:|---:|
| Fresh answers/clarifications |22/40|31/40|18/40|
| Arithmetic answers |6/8|8/8|2/8|
| History answers |3/16|13/16|2/16|
| Direct copying without calls |8/8|8/8|8/8|
| Correct clarification without calls |5/8|2/8|6/8|
| Exact first tool and arguments |2/24|22/24|1/24|
| Legacy extraction |64/64|63/64|64/64|
| Legacy objective language checks |6/6|5/6|6/6|

Combined routing was correct on15/40requests. It routed exactly one request to a
tool, calculator. It never routed a history request to the specialist. Four cases
improved over the trained-only arm,17regressed,net loss13. Total/category/gain gates
fail. Preservation passes because legacy endpoints explicitly keep the original
adapter. Those72outputs,including the two prose probes,matched baseline exactly.
This does not prove automatic routing preserves arbitrary conversations.

## What was built

`scripts/combined_tools.py` implements original-adapter routing/direct answers/
clarification -> trained-adapter tool proposal -> host validation/execution/exact
value rendering. No oracle category, expected answer or story state enters model
prompts. No answer fallback or retry. Routing failures stay failures.

`scripts/combined_runtime.py` loads one base and caches two small adapter sets;
every switch checks all adapter tensors for exact equality. Generations use fresh
prompt caches. No training or merging occurred. `use_combined_tools.py` provides
opt-in CLI access; original interfaces remain unchanged.

The router prompt introduced a new instruction-following task. Prior arithmetic
or clarification performance did not transfer reliably to it. Three requests hit
the4096-token response limit; three others failed native thinking completion.
It also guessed history answers or requested information already supplied. A
correctly executed tool cannot help when routing never reaches it.

## What remains useful

Adapter switching and preserved original endpoints worked. Exact rendering avoids
a model rewriting a tool's value. An explicitly labeled offline diagnostic
replayed the trained arm's first calls on the24known tool tasks: model answers
were21/24,host-rendered values22/24. That bypasses routing and is NOT an end-to-end
combined score. It shows a limited useful component, not a successful agent.
The sole actual combined tool answer was rendered correctly.

Eight pairs share identical visible context/question but have different legal
journals; four pairs require different answers, four retain the same answer.
Fixtures are simulator-generated, not learned story ingestion. No broad wording,
arbitrary-tool-use or general intelligence claims follow from these small tests.

## Audit correction and limitations

The new dataset generator initially confused holder status `held` with the actual
person stored in `value`. Three expected answers were wrong. The final audit
caught this; `combined-tools-corrected-eval.json` changes only those three labels.
All three arms were rescored from unchanged saved generations. Original datasets,
manifests,run snapshots and per-arm records remain preserved; their historical
counts are superseded by the corrected summary linked above. No model reruns,
prompt changes or favorable-case selection were used to obtain corrected scores.

The new renderer also lacked `held` handling. It now returns the person value;
unit and real-history integration tests cover this. That branch was never reached
in the combined GPU run, which made zero history calls, so this code fix changes
none of its recorded answers. A metadata guard now avoids relabeling a previous
generation if a later generation fails before producing a record. No such metadata
failure occurred in the saved comparison. Completed source snapshots are intact.

101focused CPU tests pass. Audit covers336cases,370generations,34replayed tool
calls,19data files,three corrected labels,unchanged adapters,and72identical legacy
outputs. The single specialist generation in the combined run exactly matched
its trained-only counterpart. All successful clarification questions were inspected.

Peak across runs:1.939GiB MLX,1.323GiB RSS,no new swap. Fresh-case generation time:
original56.5s,trained53.6s,combined180.5s; combined consumed14,544tokens versus
3,943original/2,108trained. GPU arms ran serially. No pending jobs,commit,push or
original reserved-test access. Local ignored weights/data still need backup.

## Next recommendation

Keep the trained adapter available for explicitly selected tool tasks. A bounded
next comparison should use a caller-selected mode (ordinary answer or tool request),
validate missing structured fields,and render exact results. This removes the
unreliable autonomous router without pretending the model learned to route.
Do not start another training candidate or silently promote this combined mode.
