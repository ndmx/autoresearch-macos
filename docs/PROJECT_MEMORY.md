# Project memory: first prototype

September 29, 2026. This is a deterministic memory tool, not a trained memory
model or evidence that a model understands corrections. All examples are fictional.
No personal notes are imported. Existing model defaults and historical runs are unchanged.

## Understand and predict

A fact has two times: when it applies, and when we learned it. A later correction
can change our present account of the past without changing what was known then.
Predict: if a September 5 correction changes the September 1 owner from Maya to Leo,
who is returned for September 3 with and without a September 3 knowledge cutoff?
Then run the two queries below and inspect their evidence.

## Contract and bounded verification plan

Use exact structured subject/key queries, ISO dates, and immutable claims loaded
from JSON. Validity uses inclusive start/exclusive end; knowledge dates are
inclusive. Missing knowledge cutoff means all loaded records, not today's date.
A correction names an earlier claim and replaces its entire validity interval.
A real change uses a separate validity interval. Overlapping unequal active values
return conflict, not newest-wins. Matching claims retain all supporting sources.
No active evidence returns unknown. Corrections preserve the replaced claims.

Hypothesis: these rules distinguish historical truth, historical knowledge,
conflict and absent evidence without silently overwriting any source.
Acceptance: all authored contract tests and the existing history tests pass;
the two CLI examples return Leo and Maya with the correct supporting records.
Budget: CPU-only unit/CLI checks; no downloads, training, inference or GPU jobs.
These are authored software checks, not a held-out model evaluation.

## Try it

From the repository root:

```sh
python3 scripts/query_project_memory.py examples/project-memory/notebook.json --subject Atlas --key owner --valid-on 2026-09-03
python3 scripts/query_project_memory.py examples/project-memory/notebook.json --subject Atlas --key owner --valid-on 2026-09-03 --known-on 2026-09-03
python3 scripts/query_project_memory.py examples/project-memory/notebook.json --subject Atlas --key hosting --valid-on 2026-09-03 --known-on 2026-09-03
```

The first answer is Leo citing n4 and original n1; the second is Maya citing n1;
the third is a conflict citing n2 and n3. On September 10 ownership becomes Nora.
The hosting correction n5 resolves the provider conflict for later knowledge cutoffs.

## Limits and next lesson

Sources are supplied text references, not authenticated documents. The tool checks
structural consistency, not whether the claims are true. Dates have day precision;
same-day intermediate knowledge cannot be queried. No semantic search, natural
language extraction, model routing, automatic ingestion, deletion/retraction,
partial-interval correction, or concurrent persistent writer is implemented.
Notebook JSON provides persistence; the CLI only reads it. The Python add method
appends in memory and rejects invalid records before mutation.

Next: freeze a fresh small question set and compare a model reading raw notes
against the same model using this tool. Measure exact answers, supporting evidence,
conflict recognition and invented facts independently. Keep tool correctness
separate from the model's ability to choose dates and interpret requests.

## Verified result

All 12 new contract/CLI tests pass under system and repository Python. All 10
existing history tests pass under repository Python. The CLI checks confirm Leo
versus Maya and unchanged notebook bytes. No full-suite run or model evaluation.

## Model integration follow-up

The [opt-in model integration](PROJECT_MEMORY_INTEGRATION.md) now exists. Its
paired pilot stopped at the swap guard after three complete outputs. Tool
correctness is verified; improved model reliability remains unestablished.
