# Six local model tools

Built September 28, 2026. These extend the system around the model. They do not
update weights, train reasoning, or guarantee that the model follows feedback.

| Tool | Capability | Source of result |
| --- | --- | --- |
| `calculator` | Exact rational decimal arithmetic; bounded expressions | Deterministic solver |
| `scratchpad` | Persistent JSON notes, isolated by session | Model-supplied memory, not verified facts |
| `world_state` | Initialize entities, apply legal events, query locations/holders | Existing deterministic miniature-world simulator |
| `route` | Check directed paths and shortestness; separate BFS solver mode | Feedback or deterministic solution, explicitly labeled |
| `document_search` | Keyword search over five project documents, with line references and hashes | Retrieved evidence; text is untrusted data |
| `failure_collector` | Store attempts for operator review and candidate export | Unreviewed records, not automatically correct training labels |

Implementation: [toolbox](../scripts/model_tools.py), [bounded model loop](../scripts/tool_agent.py),
[JSON-lines CLI](../scripts/use_model_tools.py), [Qwen wrapper](../scripts/run_tool_agent.py),
[tests](../tests/test_model_tools.py), [demo requests](../examples/model-tools-demo.jsonl).

## Use without loading a model

From the repository root, run all six tools through the demo. Choose a fresh
session when repeating it: world initialization intentionally refuses to erase
existing state. SQLite files persist under ignored `runs/`.

```bash
python3 scripts/use_model_tools.py --catalog
python3 scripts/use_model_tools.py --session demo-1 < examples/model-tools-demo.jsonl
```

Each input line is one request; each output line is a success/error object:

```json
{"tool":"calculator","arguments":{"expression":"0.1+0.2"}}
{"tool":"scratchpad","arguments":{"action":"put","key":"goal","value":{"destination":"hall"}}}
{"tool":"route","arguments":{"mode":"check","edges":[["A","B"],["B","C"],["A","C"]],"start":"A","goal":"C","path":["A","B","C"]}}
```

The calculator returns `3/10` exactly. The route checker rejects the longer path
with `not_shortest`, without disclosing the solution or its length. Solver mode
omits `path` and returns the shortest path explicitly. Edges are directed and
unweighted. Equal-length shortest routes are accepted.

World events are structured `{action,subject,target}` records. Supported actions
are `move`, `place` (initial placement), `pick_up`, and `drop`. The model or caller
must translate text into these events; the simulator does not understand prose.
The demo confirms that a dropped key stays in the garden when Maya moves to the
hall. Invalid event batches leave the previous state intact.

## Use with the original Qwen model

The wrapper uses the existing local four-bit Qwen3-1.7B parent. It validates model
file hashes and records model output, tool requests, errors and responses. It
uses nonthinking, greedy generation and at most three calls, 384 generated tokens
per response, and 4,096 context tokens. This is an explicit JSON protocol, not a
new trained tool-calling adapter. Other model backends can supply the `generate`
callback to `run_agent`.

```bash
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 python scripts/run_tool_agent.py --allowed calculator --prompt 'Use the calculator for (73+19)*4-8. Return the numeric answer.'
```

Run exactly one GPU process at a time. Caps remain 11GiB MLX active/cache, 8GiB
process RSS and 128MiB new system-wide swap, with a ten-minute wall-time guard.
Each invocation saves a fresh run directory. `--smoke` runs the four integration
examples serially and saves a uniquely named record in `docs/records/`.

Host code controls allowed tools and can disable route solving. Evaluation uses
only calculator or route: no document retrieval or scratchpad answers. The loop
rejects malformed JSON rather than silently repairing it or supplying a fallback
answer. A final response is not automatically a verified response.

Attribution is recorded as `model_only`, `tool_attempted` (no successful call),
`tool_assisted`, or `tool_solved` when the returned final string matches an explicit
calculator/route solution. All calls remain in the trace. Attribution describes
provenance, not a correctness guarantee.

## Verification and observed limitations

18 focused unit tests pass. A separate JSON-lines demo exercised nine requests
across all six tools, including persisted notes, drop semantics, route rejection,
route solving, document citations and failure storage.

Two exploratory integration runs used the same four development examples:

| Revision | Calculator | Route solver | Checker plus repair |
| --- | --- | --- | --- |
| Initial compact descriptions | 2/2 successful calls and answers | Correct final answer, but all three calls invalid | Checker rejected path; model returned it anyway |
| Clarified route arguments/instructions | 2/2 successful calls and answers | Successful solver call and correct answer | Malformed JSON before tool execution; no answer |

Both had three correct final answers out of four, but only the revised run had
three correct answers backed by successful solver calls. Do not interpret this
as a held-out accuracy improvement: these are tiny integration examples, reused
after interface debugging. Reliable checker-driven repair is **not established**.
Only calculator/route were exercised by the real model; the remaining tools were
verified through software tests and the CLI, not autonomous model use.

Initial [record](records/model-tools-integration.json):
`runs/model-tools-20260928T173201096871Z/run.json`, 5.77 seconds,
1.623GiB peak MLX active, 1.299GiB RSS, zero swap growth.
Revised [record](records/model-tools-20260928T173508751825Z.json):
`runs/model-tools-20260928T173508751825Z/run.json`, 3.74 seconds,
1.526GiB peak MLX active, 1.319GiB RSS, zero swap growth.
Completed snapshots are preserved unchanged, including the earlier attribution
label which predates the `tool_attempted` distinction. Inspect traces for evidence.

## Review and training-data separation

The host assigns the split (`train`, `development`, `test`, `confirmation`) and
suite. Model requests cannot set their split, approve records or export training
rows. The default is development. Only reviewed training rows are exportable.
Exposure of an exact prompt in any nontraining split quarantines its SHA256 in
that SQLite database, including previously recorded training duplicates.

Operator review file format:

```json
{"id":1,"corrected":"garden","note":"Checked against the event simulator."}
```

```bash
python3 scripts/use_model_tools.py --db runs/model-tools/state.sqlite3 --review review.json
python3 scripts/use_model_tools.py --db runs/model-tools/state.sqlite3 --export reviewed-candidates.jsonl
```

Export refuses to overwrite a file and never changes weights. Use `--split train`
only for genuinely training-origin tasks. A reviewed development failure still
cannot be exported. The demo deliberately records a development failure.

Quarantine is exact-prompt and per database; it does not detect paraphrases,
related story groups, or records in another database. Operators must still audit
candidate data and maintain split/group separation before training. Collected
categories and corrected answers require review; the collector is not a critic.

Document search is simple lexical retrieval over README, RESUME, GUIDE, STRUCTURE
and PROJECT. It is not internet search or an embedding index. No network or shell
execution is exposed. This is a trusted local prototype, not a multiuser service;
session names organize state rather than provide user authentication.

Next useful step: freeze the interface and evaluate tool selection, argument
construction, and response handling on fresh tasks, separating direct solvers
from checker-driven repair. No new training or reserved-test evaluation launched.

## Subsequent fresh comparison

The60-task/140-episode comparison is complete. Read
[results](TOOL_COMPARISON_RESULTS.md) before relying on the four-example smoke:
calculator20/20,tracking0/20,route tool arm0/20 strict protocol success,
checker-only4/20 with no verified correct final repair. Original parent only,
no weight changes. Tool selection, argument fidelity and output format are open
limitations; generic autonomous tool use is not ready for promotion.

The tracker catalog now includes explicit rules and an executable example.
[Tracker-only validation](TRACKING_INTERFACE_RESULTS.md) still found zero successful
model calls on20 fresh stories for either catalog version. The deterministic
tracker is tested, but autonomous model orchestration remains unreliable.
