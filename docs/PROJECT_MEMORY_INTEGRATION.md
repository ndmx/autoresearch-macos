# Project-memory model integration

September 30, 2026. Opt-in integration is implemented and has executed real local
model calls. The comparative evaluation is incomplete because its resource guard
stopped execution. Reliability improvement is not established.

## What runs

The existing frozen Qwen3-1.7B four-bit base with accepted direct-event adapter
receives a natural-language question and a catalog of notebook subjects/properties.
It proposes subject, key, valid_on and known_on. The caller binds the notebook;
the model cannot pick a file or write records. Strict validation rejects malformed
calls. The deterministic memory tool resolves the query; the host renders the
exact value, active citation IDs, and full correction-history evidence. A missing
field can produce a model-selected clarification. There is no retry or answer
rewrite, no training, and no replacement of any existing default.

The raw mode supplies the same model with all structured claims and asks it to
produce the answer and citations. This is structured-record comparison, not
unstructured note ingestion. The model chooses dates in memory mode; the host
cannot tell whether a valid date matches the user's intention.

## Use

From the repository root, in the existing pinned runtime:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
  --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
  python scripts/use_project_memory.py examples/project-memory/notebook.json \
  'Who owned Atlas on 2026-09-03, as known on 2026-09-03?'
```

The default mode is memory; add `--mode raw` to answer directly from the records.
The CLI prints the selected query, answer, evidence, trace and model identity.
Malformed requests exit2; a clarification is a valid response. CPU-only queries
remain available through `scripts/query_project_memory.py` without model memory.

## Frozen pilot and observed results

[Protocol](PROJECT_MEMORY_INTEGRATION_PROTOCOL.md). Fresh authored data: two
fictional notebooks,24 cases across six categories,48 planned generations. No
prediction reply arrived before inference. Every complete label was authored
explicitly and cross-checked against the memory rules before inference.

Run: `runs/project-memory-20260930T122343744008Z`.

| Recorded case | Raw records | Memory integration |
| --- | --- | --- |
| Cedar owner on October3 using all information | Incorrect: Bea, citation Cedar-4 | Correct: Dee, citation Cedar-7; ancestors Cedar-4 and Cedar-1 retained |
| Cedar owner on October8, as known October6 | Interrupted during generation | Incorrect: Dee; model chose valid_on October6 and known_on null |

The second memory query should have used valid_on October8 and known_on October6,
which returns Bea. A schema-valid query can still misread temporal intent.
Only three outputs completed: one raw, two memory. One observed fix and one
memory error are examples, not statistically meaningful performance estimates.
There are45 missing completed outputs: one interrupted attempt and44 unattempted.
All24 planned cases per arm remain in the intended evaluation; no acceptance or
aggregate improvement claim is made. Do not present0/1 versus1/2 as final scores.

System-wide swap grew156.12MiB, exceeding the predeclared128MiB limit after9.12s
including startup. Recorded peak MLX1.986GiB; peak RSS1.213GiB. The swap measure is
system-wide and does not establish that this process caused all growth. The
resource guard stopped the run; no retry or weaker limit was used. The partial
snapshot is preserved unchanged. Interrupted fourth-generation text was not
captured by the existing runtime; no answer or score is invented for it.

## Verification and limits

37 focused tests pass:14 new integration tests,12 notebook tests,one existing
memory-instrumentation test and10 existing history tests. CPU test doubles verify
20 gold queries, exact citations, correction lineage, malformed/duplicate JSON,
missing/extra arguments, path refusal, prompt field selection, clarification,
read-only snapshots and scoring of wrong dates/unsupported claims. The test with
instruction-like source text checks host data handling only, not model resistance.

[Audit](records/project-memory-integration-audit.json) verifies14 snapshotted source
files, two input files, all three recorded generations/prompts/results/scores and
two tool calls via CPU replay. Base/adapter file hashes still match the run.
No full-suite or model-retention test was performed. No training, model/data
download, commit, push, default change or original reserved-test access.

Next: inspect machine memory availability, then record a separate continuation
plan for only the45 incomplete slots. Preserve this snapshot and completed outputs;
keep prompts, data, weights, scoring and limits fixed, and document the interrupted
attempt. Do not tune prompts on these observed failures before completing the
comparison. Treat this pilot as opt-in and experimental in the meantime.

## Resource allowance update

At the user's request, future project-memory runs now allow512MiB system-wide
swap growth; other guards remain unchanged. See the
[amendment](PROJECT_MEMORY_RESOURCE_AMENDMENT.md). The prior results above used
128MiB and remain unchanged. No inference was restarted for this configuration
change. Six guard tests and14 integration tests pass.

## Authorized restart outcome

The user requested restart after raising the allowance. The separate continuation
`project-memory-continuation-20260930T132118138738Z` preserved all3 completed
outputs and attempted Cedar-02/raw. It stopped after4.51s at1703.69MiB system-wide
swap growth, above512MiB. Peak MLX1.991GiB/RSS1.120GiB; no new output completed.
All45 unfinished slots remain. No inference is running or automatically scheduled.
Three continuation tests pass; [audit](records/project-memory-continuation-audit.json)
checks17 source files,2 input files,3 inherited outputs and2 calls, unchanged parent
and model hashes. Both failed snapshots remain intact. Further progress requires
addressing system memory pressure or an explicitly revised resource policy.

## October1,2026 — full comparison verified with2.5GiB allowance

Latest [results](records/project-memory-2560-results.json) and
[audit](records/project-memory-2560-audit.json) supersede the earlier incomplete
comparison. User authorized2.5GiB (2560MiB) swap-growth allowance. New continuation
`project-memory-continuation-20261001T155859049041Z` generated45 remaining outcomes
and inherited the original3 unchanged. All48 slots now have recorded outcomes;
failures count against the original denominators. No prompts, labels, weights,
sampling settings or scoring changed. The prior512MiB attempt had zero new outputs.

| Metric | Raw structured notes | Model-selected memory query + exact host answer |
| --- | ---: | ---: |
| Exact answer and active citations, or correct clarification | 0/24 | 9/24 |
| Exact citations on complete questions | 0/20 | 9/20 |
| Correct clarification | 0/4 | 0/4 |
| Cases asserting values unsupported for the asked question | 8 | 10 |
| Completed answer objects | 8 | 21 |
| Generation failures | 12 | 0 |
| Invalid output / rejected tool call | 4 | 3 |

Memory categories: corrected past2/4, knowledge cutoff0/4, ownership change3/4,
conflict2/4, unknown2/4, clarification0/4. Exact query arguments7/20; two additional
answers matched despite different arguments. Nine primary fixes, zero regressions
against a zero-scoring baseline. Acceptance fails:9/24 is below22/24, conflicts and
clarifications are not all correct, and unsupported assertions remain. Keep the
integration experimental/opt-in. This small authored two-notebook test does not
establish general model quality or reliable memory use. Raw scores include11
response-token-limit failures, one unfinished-thinking failure, four malformed
answers and eight incorrect answers. They are not evidence that all raw-record
reasoning is wrong. No model was trained in this experiment.

Runtime597.31s including startup/final checks. Peak MLX2.002GiB, RSS1.321GiB,
observed swap growth0MiB for this continuation. The allowance was configured but
not exercised; do not attribute success solely to the higher limit. The first3
outputs used the original resource policy, so this is not a throughput comparison.

After all45 new outcomes were saved, finalization failed because the continuation
appended into the same in-memory list used as its parent reference. The parent
file was never mutated. Snapshot retains its honest failed status/error. Separate
CPU audit verifies all48 generations, prompts, results and scores,24 calls,17
source files,2 input files, parent hash and model-file identities. Source was fixed
to deep-copy inherited outputs; a regression test covers the finalization boundary.
No inference was repeated. Seven guard tests and four continuation tests pass.

Nothing is running. Next useful work is to separate intent selection from temporal
resolution: caller-supplied fact date and knowledge cutoff can make the query
explicit. Any new natural-language comparison needs a fresh protocol and cases;
do not tune and rescore this completed suite as fresh evidence.
