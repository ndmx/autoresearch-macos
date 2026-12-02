# Tracking workbench

A local comparison runner and offline failure viewer. Open the current preview at
http://127.0.0.1:8876/ while its local server is running, or open
`runs/workbench-preview/index.html` directly. The preview imports the existing
32-task confirmation; opening it does not run models.

## What it does

- Compares two writers, preserving raw drafts, delivered text, fallback reasons,
  model identity, memory measurements and provenance.
- Replays authoritative events and shows state changes and required next actions.
- Filters cases by family, search, reviewed improvements/regressions or fallback.
- Lets you add a manual pass/fail decision and reason. Click **Download report**
  to retain edits; browser edits do not change the original report on disk.
- Checks typed action lists against world preconditions and goal completion.

Canonical acceptance, manual semantic correctness and fallback success are
separate. A grammatical rejection can be a valid paraphrase. Manual review is a
human judgment, not an independent learned verifier. The imported confirmation
was reviewed once, unblinded, by Codex. This tool does not update model weights.

## Commands

Run from the repository root. Create a new output path for every run.

Generate a viewer from frozen evidence without inference:

```sh
python3 scripts/tracking_workbench.py demo --output runs/my-viewer/index.html
```

Run two smoke cases sequentially using the original and adapted 1.7B writers:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen \
  --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 \
  python scripts/tracking_workbench.py run examples/workbench-smoke-cases.json \
  --limit 2 --output runs/my-comparison/report.json
```

The report gets a sibling HTML viewer and an artifacts directory containing
source snapshots and input cases. New outputs start unreviewed. `--writers`
accepts two distinct choices from `small`, `parent-1.7b`, `plan-1.7b`.
Default limit is four cases; maximum is 100. Each generation has a five-minute
timeout. Failures stop the batch and retain partial evidence. Models load in
separate sequential processes; the 1.7B writers retain the 11 GiB driver,
8 GiB RSS and 128 MiB swap-growth guards. These are runtime guards, not a
promise that every allocation can be intercepted. Do not run concurrent GPU jobs.

Load a saved JSON report with **Load report**, or build another offline viewer:

```sh
python3 scripts/tracking_workbench.py view runs/my-comparison/report.json \
  --output runs/my-comparison/review.html
```

Validate actions without loading a model:

```sh
python3 scripts/tracking_workbench.py check-actions \
  examples/tracked-plan-location.json examples/workbench-actions-valid.json
```

The invalid companion `examples/workbench-actions-invalid.json` deliberately
retrieves from the wrong room and exits with status 1.

To restart the preview server:

```sh
python3 -m http.server 8876 --bind 127.0.0.1 --directory runs/workbench-preview
```

## Inputs and limits

Copy a case with **Download selected case**, then edit its story, initial state
and events consistently. Supported inputs are a case, a list, a `cases` wrapper,
or the existing evaluation dataset format. IDs must be unique. The simulator
uses the structured events as truth; it does not verify that arbitrary story
wording agrees with them. Supported families are supply, location, ownership
and tools. Typed actions use the existing closed operation schema.

The browser is an offline viewer/review editor. Start new inference batches from
the CLI; no browser training controls or automatic retraining were added.
Imported task scores exclude prose. Existing prose evaluation remains necessary
before any future training promotion. Downloaded review reports retain original
hashes as source provenance plus review history; edited review judgments are new
annotations, not immutable original evaluation evidence.

## Verification

[Integration record](records/tracking-workbench-integration.json): 20 focused
unit tests and four real model calls. All four raw drafts and deliveries exactly
match frozen evidence; the cases deliberately include a fix and a regression.
Peak live driver use was 4.411 GiB with no positive swap growth. This validates
the workbench integration, not a new model improvement. Browser checks covered
filters, replay, report import, review editing, desktop/mobile layout and console
errors. No weight changes, checkpoint promotion or original final-test access.
