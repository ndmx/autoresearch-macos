# AutoResearch experiment discipline

Read `docs/RESUME.md` for the active task. The goal is to learn computer science by
building a model that eventually performs useful, measurable tasks. The current
focus is a miniature-world specialist; the combined corpus and original BPB
baseline remain separate research tracks.

## Current decision

All48 memory pilot outcomes are audited. Raw0/24 versus memory9/24; acceptance
fails, especially knowledge-date selection and clarification. User-authorized
swap allowance is2560MiB for project-memory entry points only. No jobs running.
The run saved all outcomes before a bookkeeping assertion failure; parent files
were unchanged, CPU audit verified all results, and live runner aliasing was fixed.
See [results](docs/PROJECT_MEMORY_INTEGRATION.md). No training, automatic new
candidate or reuse of these cases as fresh evidence.

### Previous512MiB restart

Authorized restart completed as a failed attempt:512MiB swap allowance was
exceeded by1703.69MiB system-wide growth during the first unfinished slot.
No new outputs;3/48 remain recorded. Preserve both snapshots; no automatic retry
or further limit increase. See the handoff and continuation results.

### Prior swap allowance change

User authorized increasing the project-memory swap-growth allowance to512MiB.
[Resource amendment](docs/PROJECT_MEMORY_RESOURCE_AMENDMENT.md) supersedes the
original128MiB cap for future project-memory runs only. No inference restarted;
continue only incomplete slots with this changed resource policy recorded.

### Previous resource-stopped comparison

Project-memory model integration is implemented, opt-in. The fixed comparison
resource-stopped after3/48 complete outputs when system-wide swap growth reached
156.12MiB (128MiB cap). Preserve the partial snapshot; no reliability claim, prompt
changes, training or automatic retry. See [results](docs/PROJECT_MEMORY_INTEGRATION.md)
and [handoff](docs/RESUME.md). Next is a documented continuation for incomplete
slots only after checking resource availability, with the frozen protocol retained.

### Previous explicit-mode result

[Explicit modes](docs/EXPLICIT_MODES_RESULTS.md) completed. Original17/40,
trained31/40,explicit33/40fresh requests. Explicit complete requests32/32,ambiguous
1/8. Two net fixes with unchanged specialist outputs and all72legacy outputs
preserved. Caller selection/host rendering provide the gains; no weights changed.
Useful opt-in complete-task mode,not a general replacement: total/ambiguity gates
fail. No label corrections were needed; gold history was checked independently.
Next proposed work is structured caller fields for missing operation/entity/time,
clearly labeled host validation. No additional candidate,training sweep,heldout
recycling or default change is authorized by this completed protocol.

## Before an experiment

Explain the concept and record a short hypothesis, the proposed change, the
metric, expected behavior, and a bounded compute budget. Define the comparison
and acceptance criterion before looking at results. Give the user an opportunity
to predict behavior as part of the lesson. Do not substitute repeated parameter
search for understanding.

Use `docs/GUIDE.md` for commands. The root `experiment.json` selects reconstructed
v1; `experiments/mixed-v2.json` selects the combined intact-record corpus. Run
training through `scripts/run_reconstructed.py` with an explicit configuration.
Use `--check` to validate without training. Miniature-world answer-only training
uses `scripts/train_mini_world.py` and `experiments/mini-world-v1.json`; follow
[its predeclared protocol](docs/MINI_WORLD_TRAINING.md). Its simulator supplies labels.

## Evidence and evaluation

- Change one primary factor in a controlled comparison; label exploratory work.
- Compare BPB only under matching data/tokenizer, budgets, runtime, and evaluation
  protocol. Use matched seeds for paired trials and confirmation seeds for gains.
- Evaluate specialist behavior with checked answers and per-category accuracy;
  language-model loss alone is not task success.
- Keep final tests out of experiment selection. Prevent example and story-group
  leakage; document what a held-out split actually withholds.
- Exclude resumed runs from throughput comparisons. Preserve source, config,
  environment, data, metrics, and checkpoint provenance for all outcomes.
- Do not alter completed run snapshots or bypass checksum/cache validation.
- Distinguish simulator answers, model generations, hypotheses, and measured gains.

## Resource limits and reporting

The tested machine has 16 GB unified memory. Start with one training run at a time
and a bounded smoke test for new training paths. Inspect MPS tensor and driver
memory separately. If memory fails, stop and diagnose; adjust batch/model settings
in a new documented experiment. Do not silently run repeated recovery trials.

After an experiment, report configuration/run ID, metric and behavioral outcomes,
comparison limits, and the decision with its evidence. Record unsuccessful results
as well as successful ones. No automatic commit or push is implied by a result.

Update `docs/RESUME.md` with the stopping point and next step, append dated evidence
to `docs/PROJECT.md`, and update `docs/GUIDE.md` if operation changes.


Current controlled-event candidate passed its frozen pilot: see
[direct-event results](docs/DIRECT_EVENTS_RESULTS.md). Keep exact sentence grammar,
rejection-only validation, original parent and adapter separate. Any broader or
longer-story stress evaluation needs a fresh named protocol/dataset; do not adapt
training to these completed heldout tests or equate validator success with learning.
