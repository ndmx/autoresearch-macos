# AutoResearch operating guide

Current capability: verified [one-to-four-object tracking](MULTI_OBJECT_TRACKING.md)
with defined syntax and frozen shared rules. The separate [20M corpus pilot](LANGUAGE_COMPARISON.md)
and [answer-focused comparison](ANSWER_FOCUS.md) are also complete. The
[broader story-data comparison](STORY_SCALE.md) is complete with mixed results;
The [training continuation](STORY_CONTINUATION.md) is also complete with mixed results;
See [the handoff](RESUME.md) for current jobs and the active task. Earlier training
commands describe procedures, not authorization to restart completed batches.

## 1. Set up the environment

Run from `/Users/ndmx0/Codehub/AI/autoresearch-macos` on Apple Silicon macOS with MPS available:

```sh
uv sync --frozen
```

Python is pinned to 3.10. The tested machine has 16 GB unified memory. The corpus and tokenizer are already present locally under `data/reconstructed-v1/`.

## 2. Inspect the project before changing it

Start with [the current handoff](RESUME.md) and [structure map](STRUCTURE.md). Read [the chronology](PROJECT.md) for background, then open `analysis.ipynb` with a Python kernel containing the locked dependencies. Run its cells from top to bottom. The notebook performs analysis only; it does not start training or download data. It uses the current directory as the project root unless `AUTORESEARCH_ROOT` is set.

For terminal execution without installing a notebook UI:

```sh
uv run --frozen python - <<'PY'
import json
scope = {}
for cell in json.load(open('analysis.ipynb'))['cells']:
    if cell['cell_type'] == 'code':
        exec(compile(''.join(cell['source']), 'analysis.ipynb', 'exec'), scope)
PY
```

The notebook reads the recovered chronological record, corpus metadata, and `runs/*/run.json`. Missing optional records produce an explanatory message. It does not require `results.tsv`.

## 3. Run a bounded experiment

Use the same five-minute/65,536-token budgets when comparing with the recorded baseline:

```sh
uv run --frozen python scripts/run_reconstructed.py --seconds 300 --eval-tokens 65536
```

For a quick environment check:

```sh
uv run --frozen python scripts/run_reconstructed.py --seconds 60 --eval-tokens 16384
```

Every invocation without `--resume` starts from scratch and creates a new timestamped `runs/` directory. Setup and evaluation are outside the measured training budget. The short check is not directly comparable to the five-minute baseline.

The runner snapshots the current source, verifies corpus checksums and tokenizer provenance, prepares/reuses the tokenizer, trains, evaluates, and saves metadata plus a checkpoint. Resume is explicit. Root `prepare.py` retains legacy defaults; use the runner so the active corpus and tokenizer paths are supplied correctly. The first 11 optimizer steps warm up the device and are excluded from the measured training budget, as in the earlier runner. Checkpoint writing and progress output also fall outside that budget.

## 4. Change the experiment deliberately

- `train.py` contains model and optimizer implementation.
- `prepare.py` contains tokenizer/data-loading/evaluation implementation.
- `experiment.json` is the single configuration for model/optimizer settings, seed, corpus, training/evaluation budgets, and logging/checkpoint intervals. The default preserves the experiment-376 architecture with seed 42 and a 300-second/65,536-token protocol.
- `scripts/run_reconstructed.py --check` validates and prints the configuration without training. Use `--config path.json` for a separate experiment; `--seconds`, `--eval-tokens`, `--corpus`, and `--seed` are explicit overrides saved in each run.
- `program.md` defines the experiment discipline.

Inspect the saved `train.py`, `prepare.py`, and `run.json` to confirm what actually ran. Keep seed, runner protocol, training budget, evaluation budget, corpus, tokenizer, and environment fixed for a comparison. Resumed runs are excluded from the notebook comparison table. Change one or two variables at a time. Changing preparation code can invalidate the tokenizer provenance check; build a new versioned corpus/cache instead of editing the marker to bypass it.

## 5. Find model files and results

The verified five-minute checkpoint is:

```text
runs/experiment-20260923T235002Z-3c63ae/model_checkpoint.pt
```

Each run contains:

| File | Purpose |
| --- | --- |
| `run.json` | State, metrics, configuration, environment, hashes |
| `experiment.json` | Effective validated configuration |
| `train.py`, `prepare.py`, `run_support.py` | Exact source used by that run |
| `metrics.jsonl`, `metrics.json` | Live events and full-precision final metrics |
| `training_checkpoint.pt` | Atomic recovery state while running/interrupted |
| `prepare.log`, `train.log` | Execution output |
| `model_checkpoint.pt` | Trained weights and model configuration |

The checkpoint is a small research model, not the separate downloaded Qwen model. A failed or interrupted run may have metadata/logs without a final checkpoint. Preserve completed snapshots rather than editing them in place.

### Stop and resume

Ctrl-C requests a stop at an optimizer-step boundary. The runner saves model and optimizer state, random state, training progress, and optional EMA weights. Recovery checkpoints are also written every 60 seconds by default. Successful completion saves final weights and removes the recovery checkpoint.

```sh
uv run --frozen python scripts/run_reconstructed.py --resume runs/experiment-YYYYmmddTHHMMSSZ-id
```

Use the actual run folder printed at launch. Resume requires an interrupted/failed run from the new runner, a recovery checkpoint, unchanged saved source/configuration, and matching corpus, tokenizer, Python, packages, and platform. It restores the original total budget; it does not add more time. For resumed runs, `total_seconds` describes the final process attempt; `run.json` keeps timestamps and status for every attempt. Data is replayed to restore the next batch, so resume startup gets slower for longer runs. Earlier `reconstructed-*` runs have final weights but cannot use this recovery command. A stop before the first safe training boundary may leave no recovery checkpoint.

Console progress is also written to `train.log`; `metrics.jsonl` records loss, throughput, learning-rate multiplier, checkpoint events, and memory. MPS tensor and driver allocations are reported separately. The sampled tensor peak is not a guarantee of the true transient peak or total unified-memory use. Resumed runs are useful for recovery but should not establish performance winners.

## 6. Rebuild the corpus when needed

The [recipe](records/corpus-recipe.json) pins source revisions, files, fields, row limits, and the split seed. Gated Hugging Face sources require access on the authenticated account; do not put tokens in source files.

```sh
uv run --frozen python scripts/rebuild_corpus.py --output data/reconstructed-v2
uv run --frozen python scripts/run_reconstructed.py --corpus data/reconstructed-v2 --seconds 300 --eval-tokens 65536
```

The builder refuses to overwrite an existing directory. The same recipe reproduces the same text and manifest hashes. A different recipe defines a different baseline. The Bible text and exact old mixture are not silently substituted.

`train.txt`, `validation.txt`, their document-hash lists, and `manifest.json` live together. Their tokenizer is stored under `cache/tokenizer/`. There is no separate empty dataset staging tree.

## 7. Verify and record the result

```sh
uv run --frozen python -m unittest discover -s tests -v
```

Tests use temporary fixtures and do not download datasets or train a model. They cover preparation errors, explicit document splits, repeatable corpus construction, loss guards, and chronological run analysis.

To refresh facts recoverable from Git:

```sh
uv run --frozen python scripts/recover_history.py
```

That writes machine-readable records under `docs/records/`; unknown historical outcomes stay unknown. Add new measured milestones to [PROJECT.md](PROJECT.md), using the saved run metadata as the source.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Missing `data/train_corpus.txt` | You used the legacy entry point; use `scripts/run_reconstructed.py`. |
| Corpus checksum mismatch | Restore or rebuild the recorded corpus; do not hand-edit its manifest. |
| Tokenizer provenance mismatch | Use a new versioned corpus/cache with the intended preparation code. |
| Dataset access denied | Restore authenticated Hugging Face access to the pinned gated source. |
| No comparable runs in notebook | Run an additional experiment with the same provenance and budgets. |
| MPS unavailable | Use a compatible Apple Silicon/macOS environment; preparation currently enforces MPS. |

Data, environments, and weights stay Git-ignored. Code, the guide, chronology, notebook, recipe, and small evidence records can be versioned. No background experiment loop is started by setup or analysis.

## Watch what training changes

Run `uv run --frozen python scripts/watch_learning.py` to regenerate the fixed-prompt comparison in `docs/records/watch-learning.json`. This performs inference only and never edits checkpoints or starts training. It loads each snapshot in a separate process, verifies source/tokenizer/checkpoint hashes, and checks matching architecture, training settings, seed, and corpus across stages.

The stages are a reconstructed untrained initialization, the saved 10-second run, and the configured five-minute baseline. These are **separate fresh runs**, not a continuous trajectory: each budget had its own time-based learning-rate schedule. No original step-zero checkpoint was saved, so the untrained reference is reconstructed using the saved architecture, seed, initialization procedure, and parameter dtypes.

Four fixed prompts cover story, Python, arithmetic, and explanatory text. Each uses a fixed sampling seed, temperature 0.8, and 64 generated tokens without top-k/top-p filtering, repetition penalties, or special-token suppression. Displayed next-token probabilities come from the original distribution at temperature 1, before sampling. Saved token prefixes support replay of recorded inference; playback is not live training. `<|reserved_0|>` is the model's document-start token and is deliberately left visible.

The outputs are unedited. More grammatical text does not imply correct arithmetic, executable code, or instruction following. The simple reference continuations and their per-token negative log probabilities are demonstrations, not a benchmark or proof of generalization; prompts have not been checked for training-set overlap. Regeneration can vary with hardware/package changes despite seeded sampling.

## Audit source balance and exposure

```sh
uv run --frozen python scripts/audit_corpus.py
uv run --frozen python scripts/audit_kjv.py --file kjv.csv
```

The first command uses local Hugging Face cache files only, restores per-record source attribution, verifies the original source/corpus/tokenizer hashes, and counts tokens both before and after blank-line splitting. It replays the configured baseline's 582 actual training batches and eight evaluation batches, checking exact tensor equality against the saved loader. It does not run the model or change the data. The result is `docs/records/corpus-audit.json`. A different completed run can be supplied using `--run runs/<name>`.

The second command inspects verse CSV structure and measures candidate chapter text without writing a new corpus. The result is `docs/records/kjv-audit.json`; it records the inspected file checksum. The current corpus still excludes KJV. Manually discovered download-origin/duplicate-file annotations in that record are additional evidence and are not regenerated by the verse parser.

Corpus percentages use content tokens, not rows or bytes. Runtime target counts include internal document-start tokens; the report separates those from content. Unique coverage means distinct token positions within original fragments, not semantic uniqueness. Questions and answers are currently split at blank lines and packed independently; preserve original records in any next corpus/loader version.

## Combined code, math, conversation, and Bible experiment

The new corpus is `data/mixed-v2/`. `experiment.json` still points to the old baseline; select the new experiment explicitly:

```sh
uv run --frozen python scripts/run_reconstructed.py --config experiments/mixed-v2.json
```

The intended token shares are code 30%, math 30%, conversations 25%, and Bible 15%. `document_data.py` selects whole records by token deficit, cycles each group independently, and uses the training seed for reproducible within-group order. Validation uses fixed seed 0. Shares approximate the targets over finite prefixes; they are not probabilities of correct answers. Bible translation shares follow chapter cycling, not a separate 50/50 token quota.

JSONL preserves code whitespace, blank lines, and complete conversations. Existing question/answer sources use `User:` and `Assistant:` labels. Sources with only a response remain reading material; no questions or explanations were invented. Bible records are full chapters with translation/book/chapter headings. KJV and ASV versions of the same chapter stay in the same split. The original seven sources retain their previous document-level split assignments. This does not claim semantic deduplication or eliminate related passages elsewhere in the corpus.

Long records continue across context windows without discarded tails. A context window remains 2,048 tokens: earlier context beyond that is unavailable, and ordinary causal attention can cross a BOS boundary between records. This is full-token language-model training, not assistant-only supervised loss. An epoch number is not meaningful for independently cycling groups; use steps and processed tokens instead.

The existing tokenizer is copied with identical hashes and is never retrained on validation or Bible text. Precomputed token pools avoid repeated text tokenization during training. Source snapshots include `document_data.py`, and runner schema 3 keeps comparisons separate from schema 2. Legacy corpus caches and completed runs remain usable.

To rebuild, retain the pinned Hugging Face cache and both files in `EN-English/`, then choose a new directory:

```sh
uv run --frozen python scripts/build_mixed_corpus.py --output data/mixed-v2-rebuild
```

The builder refuses existing outputs. The frozen manifest records local Bible hashes, old source revisions, mixture weights, record membership, and token-pool checksums. Changing the loader or mixture is a new protocol; preserve completed snapshots.

## Learning track: state and rules

Start with [Lesson 1](../lessons/01_state_and_rules.ipynb) and the [simulator guide](../lessons/README.md). Run `uv run --frozen python -m lessons.mini_world` from the repository root to inspect the complete example trace. The lesson is independent of the training configurations and uses no neural network.

## Miniature-world dataset and scoring

Read the [v1 protocol](MINI_WORLD_EVALUATION.md) before changing generation or scoring.
The default dataset already exists; the builder deliberately refuses overwrites.
To reproduce into a fresh directory and score its development majority baseline:

```sh
uv run --frozen python scripts/build_mini_world.py --output data/mini-world-v1-reproduction
uv run --frozen python scripts/evaluate_mini_world.py --data data/mini-world-v1
```

Add `--predictions path/to/predictions.jsonl` to score model answers. Final-test
scoring requires both `--split test` and `--final-test`; reserve this for after
model selection. These commands do not train a model.

## Miniature-world specialist training

The [training protocol](MINI_WORLD_TRAINING.md) fixes the hypothesis, model,
answer-only loss, budgets, and acceptance criteria. It uses the existing tokenizer
and GPT implementation with a smaller fresh model. Check input lengths first:

```sh
uv run --frozen python scripts/train_mini_world.py --check
```

For deliberate training, `--smoke` checks memorization of eight training examples;
omitting it runs the full configured training budget. Each invocation creates a
new `runs/mini-world-*` snapshot, preserving source, training/development inputs,
tokenizer, predictions, checkpoint, and results. There is no final-test reading or
interruption-resume path in this runner. Existing run snapshots stay unchanged.

## Measure miniature-world MPS memory

To diagnose driver allocation without altering the completed model:

```sh
uv run --frozen python scripts/measure_mini_world_memory.py --source-run runs/mini-world-train-20260925T091214Z-698bc1
```

This copies verified run inputs into a new `runs/mini-world-memory-*` directory.
It measures fresh-model evaluation, 200 temporary training updates, cache clearing,
three saved-checkpoint development passes, second-model reload, and final cleanup.
Temporary training changes are discarded. Saved-checkpoint predictions must match
all 400 original development answers on every pass. Final test is never opened.
The worker budget is 240 seconds; the supervisor limit is 300 seconds plus its
30-second stop grace. Synchronized samples are not continuous memory peaks.
Results and source hashes are in the new snapshot; failed attempts are retained.

Future miniature-world training runs automatically record `memory_phases` around
cache cleanup after initial evaluation, after releasing training state, after
saving/releasing the trained model, and after releasing the reloaded model.
Cleanup happens between phases, not on every training update.

To verify the current cleanup helper using an existing frozen checkpoint:

```sh
uv run --frozen python scripts/measure_mini_world_memory.py --source-run runs/mini-world-train-20260925T091214Z-698bc1 --phase-cleanup
```

This diagnostic adds the current cleanup helper to a new snapshot and checks all
400 original development predictions. It does not modify the saved source run.

## Paired model-behavior diagnostic

```sh
uv run --frozen python scripts/diagnose_mini_world.py --source-run runs/mini-world-train-20260925T091214Z-698bc1
```

This snapshots the checkpoint and inputs, replays 200 development stories in four
simulator-checked forms, and saves all 800 predictions. It does not train or read
final test. See [protocol and limits](MINI_WORLD_DIAGNOSTIC.md). The supervisor
budget is 180 seconds plus its stop grace.

## Single-event rule probes

```sh
uv run --frozen python scripts/probe_mini_world_rules.py --source-run runs/mini-world-train-20260925T091214Z-698bc1
```

Enumerates same-length pairs with one changed event, verifies simulator labels,
excludes exact training overlaps, and measures both-correct pair accuracy against
shortcut baselines. Frozen run snapshots contain every prediction. No training
or final-test access. See [design and limits](MINI_WORLD_RULE_PROBE.md).

## Matched-contrast training experiment

See the [predeclared contrast protocol](MINI_WORLD_CONTRASTS.md). The generated
`data/mini-world-contrasts-v1/` already exists; builders refuse to overwrite it.

```sh
uv run --frozen python scripts/build_mini_world_contrasts.py --output data/mini-world-contrasts-v1-reproduction
uv run --frozen python scripts/train_mini_world.py --config experiments/mini-world-contrasts-v1.json --check
```

Omit `--check` only to deliberately launch a new bounded training run. Compare its
final development predictions and run the existing single-event rule probe on its
saved run directory. Final-test data is neither copied nor scored by this workflow.

## Training fit and depth comparison

To measure seen training pairs without updating weights:

```sh
uv run --frozen python scripts/probe_mini_world_rules.py --source-run runs/mini-world-train-20260925T094450Z-518faa --training-fit
```

This creates a `mini-world-fit-*` snapshot and labels results as training fit,
not generalization. Omit `--training-fit` to run the unseen synthetic rule probes.
The [depth protocol](MINI_WORLD_DEPTH.md) defines the separate four-layer experiment;
its configuration is `experiments/mini-world-contrasts-depth4.json`. Use the trainer's
`--check` before deliberately launching any new run.

## Carrier-only curriculum stage 1

The [curriculum protocol](CARRIER_CURRICULUM.md) fixes role/order holdouts and a
paired-accuracy gate before any complexity is added. Dataset builder:
`scripts/build_carrier_curriculum.py`; configuration:
`experiments/carrier-curriculum-v1.json`. Use the existing trainer's `--check`
mode for preflight. Build into a fresh directory to reproduce; existing outputs
cannot be overwritten. This is a separate, simpler evaluation distribution and
its scores are not directly comparable to mixed-story development accuracy.

The fixed longer-training comparisons use
`experiments/carrier-curriculum-5000.json` (5,000 updates / 300 training seconds)
and `experiments/carrier-curriculum-10000.json` (10,000 / 600 seconds). Use the same
trainer and `--check` preflight. These start fresh; checkpoints do not contain
optimizer state. Score seen pairs with `--training-fit` and compare development
pairs using `scripts.probe_mini_world_rules.summarize`. Do not launch a sweep.

Seed replication uses `experiments/carrier-curriculum-5000-seed43.json` with the
same trainer/preflight and training-fit commands. It changes only seed and name
from the 5,000-update seed-42 configuration; it starts fresh.

## Carrier setup-order variation

See [the two-order protocol](CARRIER_ORDERS.md). The builder retains every
original training row, adds the other/carrier/place setup, and copies dev exactly.
It refuses to overwrite outputs and never reads final test.

```sh
uv run --frozen python scripts/build_carrier_orders.py --output data/carrier-orders-v1-reproduction
uv run --frozen python scripts/train_mini_world.py --config experiments/carrier-orders-seed42.json --check
uv run --frozen python scripts/train_mini_world.py --config experiments/carrier-orders-seed43.json --check
```

Omit `--check` only for a deliberately authorized run. These configs specify
5,000 updates / 300 training seconds. Use the existing `--training-fit` diagnostic
on each saved run, then group its examples by `setup_order` for separate fit
scores. Existing dev examples and evaluation gates remain unchanged.

## Teaching and assistant data packs

See [track boundaries and limitations](TRAINING_DATA_TRACKS.md). Reproduce into
fresh directories; these commands prepare data and never launch training:

```sh
uv run --frozen python scripts/build_tracking_teaching_pack.py --output data/tracking-teaching-v1-reproduction
uv run --frozen python scripts/fetch_assistant_pilot.py --revision f73fe857d519ff6ac5af2ea67c4d3834da7b8bcc --output data/assistant-pilot-v1-reproduction
```

These export messages arrays for a separate supervised chat/target adapter, not
the current answer-only runner. Keep assistant and specialist data separate.

Known pilot-fetch limitation: the streaming process lingered after printing its
completed manifest and required termination (exit 143). Output hashes were
verified before and after; inspect `docs/records/assistant-pilot-fetch-status.json`.
Address shutdown before repeating or scaling the download.

## Explicit holder/location training and continuation

[Protocol and results](TRACKING_STATE_TRAINING.md). The new runner consumes the
verified teaching pack and original carrier data. It leaves the old answer-only
runner unchanged. Preflight and first stage:

```sh
uv run --frozen python scripts/train_tracking_state.py --config experiments/tracking-state-seed42-2500.json --check
uv run --frozen python scripts/train_tracking_state.py --config experiments/tracking-state-seed42-2500.json
```

To continue a completed state-training run, pass its actual directory as
`--resume` with `experiments/tracking-state-seed42-5000.json`. `max_steps` is
the TOTAL target, not an additional-update count. Seed 43 has matching configs.
Every continuation creates a new immutable snapshot; optimizer, RNG and batch
cursor are restored. Changed data/source/model/target settings are rejected.
Legacy `model_checkpoint.pt` files cannot resume because they lack Adam state.
Checkpoints are saved at bounded stage ends, not automatically on mid-stage
interruption. Keep final tests and assistant data separate.

Each snapshot saves `training_checkpoint.pt`, raw `dev_predictions.json` and
`train_predictions.json`, separate intermediate-state and final-answer scores,
parent provenance, and the next-batch IDs. Malformed three-line output is scored
incorrect. Training still uses supplied targets, not rewards or generated failures.

## Event-by-event trace training

[Protocol](TRACKING_EVENT_TRACES.md). Build and preflight:

```sh
uv run --frozen python scripts/build_tracking_trace_pack.py --output data/tracking-traces-v1-reproduction
uv run --frozen python scripts/train_tracking_trace.py --config experiments/tracking-trace-seed42.json --check
```

The pack keeps the original full-story training split and adds simulator-checked
state-table targets. `experiments/tracking-trace-seed43.json` is the second fixed
seed. Omit `--check` only for an authorized run. A separate
`experiments/tracking-trace-smoke.json` uses two updates and a small subset.
Full final evaluations score every training/dev story; cache cleanup occurs
every eight generated tokens and between 64-example chunks. Fresh initial
evaluation uses 16 examples only.
The trace runner retains full-checkpoint `--resume` support and rejects changed
source/data/target identity. Do not use prior final-state checkpoints to resume
this different target format. Final answers remain model-generated: diagnostic
readout from a predicted state never replaces them.

Recompute the saved trace comparison (verifies hashes, scores, matched baselines
and checkpoint counters):

```sh
uv run --frozen python scripts/report_tracking_trace.py tracking-trace-20260925T115734Z-5e4a77 tracking-trace-20260925T120506Z-38cbf5
```

The report's answer-line-only metric is a post-hoc formatting diagnostic, not a
replacement for the predeclared strict scoring gates.

## One-event update training

[Protocol and overlap audit](TRACKING_TRANSITIONS.md). The new runner trains on
previous-state/event inputs and evaluates five calls chained through predicted
states. A separate gold-previous-state diagnostic measures isolated updates.

```sh
uv run --frozen python scripts/build_tracking_transition_pack.py --output data/tracking-transitions-v1-reproduction
uv run --frozen python scripts/train_tracking_transition.py --config experiments/tracking-transition-seed42.json --check
```

The second fixed configuration is `experiments/tracking-transition-seed43.json`.
Omit `--check` only for an authorized experiment; the separate smoke config uses
two updates and four training/twelve dev stories. Snapshots retain full Adam/RNG/
sampler continuation and reject changed source/data/model identities. Full runs
save `dev_predictions.json` and `train_predictions.json` as chained histories;
`single_predictions.json` contains the explicitly gold-state dev diagnostic.
Malformed outputs stop that story without simulator repair. No gold state is
injected into the primary chained evaluation and answers remain neural outputs.

Recompute the completed one-event comparison, including baseline hashes,
export/audit reproduction, own-state history checks and optimizer counters:

```sh
uv run --frozen python scripts/report_tracking_transition.py tracking-transition-20260925T122743Z-f0e323 tracking-transition-20260925T123543Z-710122
```

Both seeds failed the predeclared reliability gates. The gold-state diagnostic
must not be reported as autonomous tracking performance.

## Entity-memory architecture

[Architecture, protocol and results](ENTITY_TRACKER.md). CPU-only shared neural
updates and readout, with a fixed-template parser. Uses the existing transition
pack and original whole-story splits; no tokenizer or extra training data.

```sh
uv run --frozen python scripts/train_entity_tracker.py --config experiments/entity-tracker-seed42.json --check
uv run --frozen python scripts/report_entity_tracker.py entity-tracker-20260925T125828Z-7c657a entity-tracker-20260925T125903Z-85331d
```

Omit `--check` only for an authorized fresh run; seed43 and two-update smoke configs
are separate. The new runner has full training-state checkpoint output but no
resume CLI. Old GPT continuation remains available. Results include untrained and
zero-weight controls; replay verifies that saved neural weights drive predictions.
The entity architecture passes current dev gates but its transformed local inputs
are all training-covered. Do not report this as a general language model, a new
primitive-rule holdout, or final-test success. Unsupported sentences/drops fail
explicitly; larger worlds and longer sequences require a separate protocol.

## Frozen entity stress evaluation

[Protocol and results](ENTITY_STRESS.md). Builds an evaluation-only dataset and
uses the two fixed entity checkpoints, without training. Original model/runner
files remain unchanged; a separate wrapper supports variable story lengths.

```sh
uv run --frozen python scripts/evaluate_entity_stress.py --check
uv run --frozen python scripts/verify_entity_stress.py runs/entity-stress-20260925T131134Z-d53b82
```

Omitting `--check` creates a new immutable evaluation snapshot using the fixed
parent runs in the script. Verify saved results before repeating evaluations.
Generated stories, simulator labels and complete raw histories live inside the
snapshot. Renamed stories are paired consistency checks, not independent trials.
Unsupported actions and larger entity sets need a separate protocol.

## Curated language and hybrid comparison

Protocol: [curated tracking](CURATED_TRACKING.md). The existing final test stays
unopened. Each invocation below is a fresh run, not continued learning.

```sh
uv run --frozen python scripts/run_curated_tracking.py --check
uv run --frozen python scripts/run_curated_tracking.py --arm original --smoke
uv run --frozen python scripts/run_curated_tracking.py --arm curated --smoke
uv run --frozen python scripts/run_curated_tracking.py --arm hybrid --smoke
uv run --frozen python scripts/run_curated_tracking.py --arm curated --seed 42
```

Full arms are `original`, `curated`, `hybrid`, seeds 42/43; the declared batch is
six runs, no adaptive extension. Run one model at a time. `--check` creates the
versioned data pack if absent and otherwise checks reproducibility; no training.
The report command takes exactly six completed full run directories:
`uv run --frozen python scripts/report_curated_tracking.py RUN1 RUN2 RUN3 RUN4 RUN5 RUN6`.
It verifies saved outputs and tracker replay; it does not rerun all GPT generations.

The [separate 20M candidate corpus](SMALL_LANGUAGE_CURRICULUM.md) is already built.
Verify it without downloading or training:

```sh
uv run --frozen python scripts/verify_small_language_curriculum.py
```

`build_small_language_curriculum.py` is a one-time bounded download/build and
refuses existing completed output. Do not rerun training merely because these
commands are listed here.

## Continue the curated direct-answer models

[Continuation protocol](CURATED_CONTINUATION.md) fixes two parent runs and extends
2,000 to 5,000 total updates, preserving Adam, RNG and batch cursor. The separate
adapter copies parent source/data into a NEW run; original runners/snapshots stay
unchanged. Seed choices 42/43 select the recorded parents, not new initializations.

```sh
uv run --frozen python scripts/continue_curated_tracking.py --seed 42 --check
uv run --frozen python scripts/continue_curated_tracking.py --seed 42 --smoke
uv run --frozen python scripts/continue_curated_tracking.py --seed 42
```

`--check` is read-only. `--smoke` runs disposable two-update branches and compares
save/reload equivalence; it never becomes a continuation parent. Full invocation
reproduces all 240 parent development outputs, restores full state again, then
performs up to 3,000 additional updates. All 240 final predictions are reload-checked.
Post-update numerical equivalence uses documented tolerances; exact restored
state/batch/RNG checks remain strict. No automatic budget extension or final-test use.

`uv run --frozen python scripts/report_curated_continuation.py SMOKE42 SMOKE43 FULL42 FULL43`
verifies four completed snapshots, parent integrity, batch/token continuation,
optimizer counters and saved scores. Listed commands do not queue more runs.

## Broader extraction-language experiment

[Protocol](EXTRACTION_LANGUAGE.md). Fixed tracking trajectories, broader training
phrasing, fresh syntax/lexical evaluation, old holdouts separately diagnostic.

```sh
uv run --frozen python scripts/run_extraction_language.py --check
uv run --frozen python scripts/run_extraction_language.py --seed 42 --smoke
uv run --frozen python scripts/run_extraction_language.py --seed 42
```

`--check` creates the versioned pack once or verifies existing records; no model
scoring. `--smoke` evaluates the frozen baseline, then trains only 20 updates on a
small subset to exercise every category. Full seeds 42/43 train fresh extractors
for 2,000 updates; they do not continue existing weights. Original training loops,
models, tokenizer, tracker and parent checkpoints remain unchanged. A new adapter
constructs inference prompts from schema/text only. Baselines are scored on the
same evaluation suite and must reproduce all 240 old development answers exactly.

Verify the two completed full runs with:
`uv run --frozen python scripts/report_extraction_language.py RUN42 RUN43`.
Reporter checks saved scores and tracker replay, not full GPT regeneration.
Do not run additional trials simply because these commands are listed.

## Structured extraction comparison

[Protocol](STRUCTURED_EXTRACTION.md). Same language data and event exposure,
learned action classifier plus two pointers to sentence mentions, frozen tracker.

```sh
uv run --frozen python scripts/run_structured_extraction.py --check
uv run --frozen python scripts/run_structured_extraction.py --smoke
uv run --frozen python scripts/run_structured_extraction.py --seed 42
```

Full seeds 42/43 are fresh 2,000-update runs, not continuation. The check validates
training input/label construction and reports model size; smoke runs 20 updates
on 16 stories. Each run snapshots its source/data/baseline predictions and checks
all development triples and answers after checkpoint reload. Existing inspected
language sets are development diagnostics; the original final test stays unopened.
Verify the two full runs with:

```sh
uv run --frozen python scripts/report_structured_extraction.py RUN42 RUN43
```

This verifies hashes, fixed event exposure, optimizer counters, field scores and
full frozen-tracker replay. It does not regenerate GPT baseline predictions.
Listed commands do not authorize additional training trials.

## Frozen entity-swap diagnostic

[Protocol/results](ENTITY_SWAP_DIAGNOSTIC.md). No training: 5,280 local events per
frozen structured model, including controlled actor/object/room/schema-order swaps.

```sh
uv run --frozen python scripts/evaluate_entity_swaps.py --check
uv run --frozen python scripts/evaluate_entity_swaps.py --verify runs/entity-swaps-20260925T145350Z-be4126
```

Omitting flags creates a new bounded diagnostic snapshot; it does not update
weights. Verify the existing run before repeating inference. Full parent development
outputs are checked first; all new predictions and provenance are retained.

## Balanced entity/context training

[Protocol](BALANCED_EXTRACTION.md). Fresh structured models with the same5,712
occurrence IDs/action/template assignments, balanced entity/context substitutions.

```sh
uv run --frozen python scripts/run_balanced_extraction.py --smoke
uv run --frozen python scripts/run_balanced_extraction.py --seed 42
```

Seeds42/43 are fixed2,000-update runs, not continuations. The adapter reuses the
unchanged structured training loop and supplies balanced local-event inputs.
Original-story accuracy is reported separately from balanced-event training fit.
New confirmation wording and all previous diagnostics remain out of training.
Verify both completed full runs using:

```sh
uv run --frozen python scripts/report_balanced_extraction.py RUN42 RUN43
```

This checks provenance, exact batch/action/template exposure, optimizer steps,
scores and old/fresh tracker replay. Commands do not queue extra experiments.

## Defined-format tracking with drops

[Contract and results](DROP_TRACKING.md). Two people, one object, three rooms;
legal canonical move/place/pickup/drop events. Deterministic parsing, learned
state updates and room answers. This uses the626-parameter tracker, not the GPT.

```sh
uv run --frozen python scripts/track_canonical.py \
  --checkpoint runs/drop-tracker-20260925T152234Z-960fa3/training_checkpoint.pt \
  --story examples/drop-story.txt
```

Optional schema flags: `--people Maya Leo --object key --rooms kitchen garden hall`.
The JSON shows state columns, each predicted update and final room answer.
Unsupported wording/reference types are rejected; legal action sequences are a
caller precondition. No simulator or gold answers are used by this command.

Verify the completed two-seed batch without training:

```sh
uv run --frozen python scripts/run_drop_tracker.py --verify \
  runs/drop-tracker-20260925T152234Z-960fa3 \
  runs/drop-tracker-20260925T152306Z-abb074
```

Omitting `--verify` trains another snapshot; no additional runs are queued.

## One to four objects with shared frozen tracking rules

[Contract/results](MULTI_OBJECT_TRACKING.md). No new weights or training required.
Two people, three rooms,1–4 objects; exact canonical wording and legal events.

```sh
uv run --frozen python scripts/track_objects.py \
  --checkpoint runs/drop-tracker-20260925T152234Z-960fa3/training_checkpoint.pt \
  --objects key book coin cup --story examples/four-objects.txt
```

Each object has independent predicted memory using the same frozen model. Movements
are broadcast; object-specific events are routed explicitly. Output includes every
state and all per-object room answers. More than four objects are rejected.

Verify the completed evaluation without training:

```sh
uv run --frozen python scripts/evaluate_multi_objects.py \
  --verify runs/multi-objects-20260925T155024Z-c4278e
```

Omitting flags creates another evaluation snapshot; this script never trains.

## Matched 20M corpus comparison

[Protocol](LANGUAGE_COMPARISON.md). This runner starts fresh19.66M models, not a
continuation of an existing checkpoint. Fixed256 updates/2,097,152 tokens per arm,
paired seeds42/43; one process at a time. Do not start another batch automatically.

```sh
uv run --frozen python scripts/run_language_comparison.py --smoke
uv run --frozen python scripts/run_language_comparison.py
uv run --frozen python scripts/report_language_comparison.py runs/language-comparison-20260925T160315Z-103d8a --replay
```

The report command does no training. It verifies hashes, optimizer step counts,
matched initial weights and budgets, recomputes task scores and reloads each
checkpoint to reproduce all answers, stories and common loss streams. It writes
raw verification and blinded story-review inputs under docs/records. Subjective ratings and final gates are stored separately in the story-review and
decision records linked from the protocol.
Completed run snapshots remain immutable. Ignored data/checkpoints need separate
backup; Git alone does not preserve them.

## Answer-focused fine-tuning comparison

[Protocol](ANSWER_FOCUS.md). Warm-start both curated20M seeds; identical data,
matched additional tokens and fresh identical optimizer states. The only arm
change is the loss objective. These commands start new runs; do not automatically
repeat a completed batch.

```sh
uv run --frozen python scripts/run_answer_focus.py --smoke
uv run --frozen python scripts/run_answer_focus.py
uv run --frozen python scripts/report_answer_focus.py runs/answer-focus-20260925T163114Z-bc593a --replay
```

The report reloads checkpoints, reproduces all evaluation generations/losses and
rebuilds the full128-step input/mask streams. It checks actual supervision counts,
paired parent weights and128 optimizer updates. No training during reporting.
Story ratings remain separate from objective decision gates.

## Broader story-data experiment

[Protocol](STORY_SCALE.md). Data building refuses to overwrite completed packs;
`--from-saved` only resumes an incomplete download/build. Verifier is read-only
for data and writes a small provenance record. Current batch ID is in RESUME.
Do not restart an active batch. Commands below describe reproduction, not a new
training authorization after the bounded batch finishes.

```sh
uv run --frozen python scripts/build_story_scale.py
uv run --frozen python scripts/verify_story_scale.py
uv run --frozen python scripts/run_story_scale.py --smoke
uv run --frozen python scripts/run_story_scale.py
uv run --frozen python scripts/report_story_scale.py runs/story-scale-20260925T165227Z-84d6fa --replay
```

Training uses a frozen source snapshot and saves checkpoint/evaluation files at
256 and1024 updates. Evaluation loss streams are identical for both corpora. The
report recomputes input-stream hashes, scores and optimizer counters; --replay
also reloads all eight checkpoints to reproduce outputs and losses. Final story
rubric/decision are separate records. No automatic checkpoint resume is implemented.

After the report, review every shuffled final story in
`docs/records/story-scale-blind-stories.json` using the fixed rubric and save
`story-scale-story-review.json` before opening the separate key. Then apply the
unchanged decision gates and plot the measured loss curves:

```sh
uv run --frozen python scripts/decide_story_scale.py
uv run --frozen python scripts/plot_story_scale.py
```

These commands do not train or change checkpoints. Ratings remain subjective;
the decision script checks all32 labels and both seeds rather than selecting examples.


## Frozen story decoding comparison

[Protocol/results](STORY_DECODING.md), [all samples](STORY_DECODING_SAMPLES.md).
Completed comparison rejected the tested sampling setup. No model/CLI default changed.
These are reproduction commands, not authorization for another configuration sweep:

```sh
uv run --frozen python scripts/run_story_decoding.py
uv run --frozen python scripts/run_story_decoding.py --replay runs/story-decoding-20260925T174340Z-49e707
uv run --frozen python scripts/report_story_decoding.py runs/story-decoding-20260925T174340Z-49e707
```

First command makes a new immutable snapshot and verifies both frozen parents.
Before reporting a new run, review every shuffled sample and save its matching
`story-decoding-review.json` before opening the key. Replay verifies all token IDs,
text, stop reasons and unchanged weights; report independently recomputes repetition
and applies the fixed quality gates. No training or optimizer updates occur.


## Broader-story training continuation

[Protocol](STORY_CONTINUATION.md). These start new runs; do not duplicate an active
batch or repeat completed budgets without a new instruction. Source snapshots
and checkpoints are immutable. Continuation restores both weights and optimizer,
reconstructs/validates1,024 prior batches, then resumes at the next batch.

```sh
uv run --frozen python scripts/run_story_continuation.py --smoke
uv run --frozen python scripts/run_story_continuation.py
uv run --frozen python scripts/report_story_continuation.py runs/story-continuation-20260925T175635Z-8fc214 --replay
```

Report does not train. Rate every shuffled parent/final sample before opening its
separate key; final decision uses both seeds and unchanged predeclared gates.


Continuation decision and full sample archive: [results](STORY_CONTINUATION.md),
[all64 parent/final stories](STORY_CONTINUATION_SAMPLES.md). After the saved review:

```sh
uv run --frozen python scripts/decide_story_continuation.py
```

This only applies the fixed gates. Both-seed success is required; do not use the
seed43 pass to override the overall failure or change model defaults automatically.


## Embedding precision pilot

[Protocol and results](EMBEDDING_PRECISION.md) and [all 64 final stories](EMBEDDING_PRECISION_SAMPLES.md).
Completed training must not be relaunched merely to inspect the results. Verification:

```sh
uv run --frozen python scripts/report_embedding_precision.py runs/embedding-precision-20260925T183552Z-89c863
uv run --frozen python scripts/decide_embedding_precision.py
```

The report verifies hashes, dtypes, streams, losses and predictions, and records
first-update fingerprint matches separately from exact embedding-audit matches.
An unresolved fingerprint mismatch is not a fully reproduced training trajectory.
Use `--audit-only fp32-42` for a fresh-process first-update diagnostic without
writing the final report. No training defaults change through these commands.


## Checked short-continuation curriculum

[Protocol](SHORT_CONTINUATIONS.md). The data command creates or exactly regenerates
and verifies the existing pack; it never silently replaces records. The two runner
commands launch new experiments, so do not repeat completed runs automatically.

```sh
uv run --frozen python scripts/build_short_continuations.py
uv run --frozen python scripts/run_short_continuations.py --smoke
uv run --frozen python scripts/run_short_continuations.py
uv run --frozen python scripts/report_short_continuations.py runs/short-continuations-20260925T190214Z-9459f2
```

After reviewing all shuffled broad/short parent/final outputs and saving ratings,
apply gates with `uv run --frozen python scripts/decide_short_continuations.py`.
Reporting replays saved checkpoints, rebuilds streams/masks and checks provenance;
it does not train. Targeted and broad control receive equal input-token budgets,
not equal supervised-token counts. Held-out preference is not generated accuracy.


## Larger prose corpus and smaller-model comparison

[Protocol](PROSE_SCALE.md). Build200,000 stories from a fixed256MiB source sample;
completed packs are immutable. `--from-saved` resumes incomplete builds only.

```sh
uv run --frozen python scripts/build_prose_scale.py
uv run --frozen python scripts/build_prose_scale.py --verify
uv run --frozen python scripts/run_prose_scale.py --smoke
uv run --frozen python scripts/run_prose_scale.py
```

Runner starts four NEW models, not continued checkpoints. Do not duplicate active
runs. After completion, run `scripts/report_prose_scale.py RUN_DIRECTORY` with
`uv run --frozen python`; review every shuffled final story before opening the
key, save `prose-scale-review.json`, then run `scripts/decide_prose_scale.py`.
Evaluation/reporting does not train. Equal token budget is not equal compute;
context512 differs from historical2048 runs, so keep old comparisons qualified.


## Published TinyStories reference

[Protocol/results](TINYSTORIES_REFERENCE.md). Pinned local assets and provenance
are in `data/tinystories-reference-v1`. Evaluation creates a new immutable run;
it does not train. No remote code, native tokenizer, CPU FP32.

```sh
uv run --frozen --with transformers==4.49.0 python scripts/eval_tinystories_reference.py
uv run --frozen python scripts/report_tinystories_reference.py
```

Do not run the report against newly generated stories until all 24 full outputs
and 16 fresh 60-word excerpts have matching saved ratings in
`docs/records/tinystories-reference-review.json`. Completed current results and
all samples are already published; reruns are not required to read them.


## Larger published TinyStories reference

[Results](TINYSTORIES_LARGER_REFERENCE.md). Pinned52M assets live in
`data/tinystories-larger-reference-v1`; inference only, new immutable run per invocation.

```sh
uv run --frozen --with transformers==4.49.0 python scripts/eval_tinystories_larger_reference.py
uv run --frozen python scripts/report_tinystories_larger_reference.py
```

Report requires matching saved24 full ratings and16 fresh excerpt ratings in
`docs/records/tinystories-larger-reference-review.json`. Existing completed results
need no rerun. Previous checkpoint and records are preserved separately.


## SmolLM2 local reference

[Protocol/results/architecture](SMOLLM2_REFERENCE.md). About3.43GB pinned assets;
existing downloads are verified, not overwritten. Run from repository root:

```sh
uv run --frozen python scripts/download_smollm2_reference.py
uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 python scripts/eval_smollm2_reference.py
uv run --frozen python scripts/report_smollm2_reference.py
```

Evaluation creates a new immutable run, uses native FP16 MPS and does not train.
Report requires matching saved24 full/16 excerpt ratings in
`docs/records/smollm2-reference-review.json`. Existing results need no rerun.
Do not interpret exact cached replay as exact no-cache numerical equivalence;
check the recorded audit differences. Measured memory applies to short-context batch1.

## Fresh SmolLM2 paired tracking probe (completed)

See [protocol and results](SMOLLM2_TRACKING.md). Reproduction commands below
are not authorization to rerun or tune against these development cases.

```sh
python3 scripts/check_smollm2_tracking_cases.py
uv run --frozen --with torch==2.6.0 --with transformers==4.49.0 --with accelerate==1.4.0 python scripts/eval_smollm2_tracking.py
python3 scripts/report_smollm2_tracking.py
```

The reporter consumes the saved unblinded review; it does not generate new ratings.

## SmolLM2 LoRA pilot (completed)

See [protocol and results](SMOLLM2_LORA.md). These are reproduction commands,
not an instruction to rerun or overwrite the frozen cases. Run one worker at a time.
The following first-pilot commands are historical, before seed-specific records;
use the seed43 workflow below for the completed confirmation.

```sh
python3 scripts/build_smollm2_lora_data.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_lora.py --phase smoke
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_lora.py --phase pilot
python3 scripts/report_smollm2_lora.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/check_smollm2_lora_reload.py
```

Pilot requires completed smoke with matching data hash. Training uses fresh adapters.
Reporter needs a run-matching manual retention review. Reload checker loads the saved
adapter on the pinned local parent; it verifies one answer, not every test output.
Saved adapter weights can be loaded with `PeftModel.from_pretrained(parent, adapter_path)`.
Optimizer state is not saved; this checkpoint is not an exact optimizer-resume bundle.

## SmolLM2 LoRA seed43 confirmation (completed)

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_lora.py --phase pilot --seed 43
python3 scripts/report_smollm2_lora_confirmation.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/check_smollm2_lora_seed43_reload.py
```

Training now refuses an existing seed/phase record rather than replacing it. The
completed command is documented for provenance; no rerun is needed. The pilot
reuses the verified original memory smoke and unchanged data hash. Confirmation
report/reload tools address seed43 explicitly and preserve first-pilot records.

## Revised LoRA mix (completed; not promoted)

See [protocol/results](SMOLLM2_LORA_MIX.md). Data builder and runner refuse overwrites.
Commands are provenance, not authorization to repeat completed runs. Run sequentially.

```sh
python3 scripts/build_smollm2_lora_mix.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_lora_mix.py --phase smoke --seed 42
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_lora_mix.py --phase pilot --seed 42
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_lora_mix.py --phase pilot --seed 43
python3 scripts/report_smollm2_lora_mix.py --seed 42
python3 scripts/report_smollm2_lora_mix.py --seed 43
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/check_smollm2_lora_mix_reload.py --seed 42
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/check_smollm2_lora_mix_reload.py --seed 43
```

Reports consume separate run-matching retention reviews. Token exposure can be
reconstructed with `scripts/audit_smollm2_lora_mix_tokens.py` in the same runtime.
The mix runner is designed for these two matched seeds42/43, not an arbitrary sweep.

## Three serial steps (completed)

[Results](SMOLLM2_NEXT_THREE.md). These stages were executed serially; verification
requires both continuation records completed. Fresh confirmation was frozen before
training; no regeneration needed.
Commands below document completed work and are not a request to rerun it.

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/diagnose_smollm2_fit.py
python3 scripts/report_smollm2_fit.py
python3 scripts/build_smollm2_confirmation.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/continue_smollm2_lora.py --phase pilot --seed 42
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/continue_smollm2_lora.py --phase pilot --seed 43
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/verify_smollm2_continuation.py
python3 scripts/report_smollm2_continuation.py
```

Continuation loads revised80 adapter weights, restarts AdamW/RNG/order, and trains
80 further updates; it is not an exact optimizer resume. Verification requires both
training runs completed, loads original/revised/continued saved adapters serially,
and consumes the frozen confirmation. Final reporter uses run-matching unblinded
retention reviews. All prior records remain intact.

## Frozen stress checks (completed)

[Results](SMOLLM2_STRESS.md). Both seeds complete each stage before the next.
These commands document completed work; do not regenerate frozen data or overwrite
completed records. No training is performed.

```sh
python3 scripts/build_smollm2_stress.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/eval_smollm2_stress.py --stage order
python3 scripts/report_smollm2_stress.py --stage order
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/eval_smollm2_stress.py --stage length
python3 scripts/report_smollm2_stress.py --stage length
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/eval_smollm2_stress.py --stage objects
python3 scripts/report_smollm2_stress.py --stage objects
```

## Query-role comparison and small architecture (completed)

[Query results](SMOLLM2_QUERY_BALANCE.md), [architecture smoke](SMOLLM2_STYLE_SMALL.md).
Commands document completed work; runners protect existing records. Do not rerun
or regenerate frozen packs to overwrite evidence. Training arms run serially.

```sh
python3 scripts/build_smollm2_query_balance.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_query_balance.py --phase smoke --arm balanced --seed 42
# Pilots: each combination of --arm first|balanced and --seed 42|43, one at a time.
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_smollm2_query_balance.py --phase pilot --arm first --seed 42
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/eval_smollm2_query_balance.py
python3 scripts/report_smollm2_query_balance.py
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 python scripts/smoke_smollm2_style.py
```

Final query reporter consumes a run-matching unblinded retention review. Full-model
architecture smoke uses existing tokenizer/corpus; no pretrained teacher weights or
generated teacher data are used, and its short-run loss is not story-quality proof.

## Pretrained360M SFT (completed)

[Protocol/status](SMALL_PRETRAINED_SFT.md). Check [handoff](RESUME.md) and processes
before launching work; the recorded run and evaluation are complete. Commands below
are reproducibility references,not requests to duplicate jobs. Earlier FP16 attempts
are preserved failures; current fixed scripts use FP32 and `small-sft-fp32-*` records.

```sh
# Completed smoke and pilot; existing-record guards prevent duplication:
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_small_sft_fixed.py --phase smoke
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/train_small_sft_fixed.py --phase pilot
# Historical completion-monitor command; no monitor is currently running:
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/finish_small_sft_fixed.py
# After successful completion, use the selected experimental adapter:
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with accelerate==1.4.0 --with peft==0.14.0 python scripts/ask_small_sft.py 'Return only the second word in this list: apple, book, cup'
```

Inspect `/tmp/small-sft-fp32-pilot.log` and the run's `losses.json` for progress.
Final records: `small-sft-fp32-pilot.json`, `small-sft-fp32-evaluation.json`, and
`small-sft-fp32-decision.json`. A matching story review is required for the final
quality decision. No further automatic retry follows a failed result.

## Bounded prose repair

Protocol: [SMALL_PROSE_REPAIR.md](SMALL_PROSE_REPAIR.md). Frozen data and guarded outputs
prevent accidental reruns. Commands run serially; stop on any failure:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 python scripts/train_small_prose_repair.py --phase smoke
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 python scripts/train_small_prose_repair.py --phase pilot
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 python scripts/eval_small_prose_repair.py
python3 scripts/report_small_prose_repair.py
```

Report gates remain pending until all48 prose outputs receive a hash-bound review.

## Longer prose coverage experiment

Read [protocol](SMALL_PROSE_COVERAGE.md) and live
[pipeline record](records/small-prose-coverage-pipeline.json) before acting.
`scripts/run_small_prose_coverage.py` owns one guarded serial training/evaluation/scoring
pipeline. It completed; review and decision are now recorded. Do not duplicate. Logs are
`runs/small-prose-coverage-{supervisor,training,evaluation,scoring}.log`.
Six-update smoke,2400-update run,4GiB driver/6GiB RSS/128MiB swap caps, no retries.
All48 story outputs have a matching hash-bound review. To reproduce the decision,
run `python3 scripts/report_small_prose_coverage.py`; prose gates fail.
Pinned environment: `uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0`.
Review schema matches previous repair, with labels `starting`/`repair`,24 rows each,
IDs `coverage-story-0` through `coverage-story-23`, grammar/coherence/premise0–2 plus notes.

## Paired-state continuations

[Protocol](SMALL_STATE_PAIRS.md), [live pipeline](records/small-state-pairs-pipeline.json).
The guarded `scripts/run_small_state_pairs.py` supervisor completed; all generation
reviews are recorded. Inspect status before any GPU work. It trains once, evaluates both checkpoints, then scores;
failure stops later phases. Log files: `runs/small-state-pairs-{supervisor,training,evaluation,scoring}.log`.
The hash-bound `small-state-pairs-generation-review.json` covers all144 outputs.
`python3 scripts/report_small_state_pairs.py` reproduces the failed pair/prose gates.
No automatic further training. Dependency environment remains pinned to Transformers4.49.0,
PEFT0.14.0,Accelerate1.15.0 and locked Torch2.6.0.

## Frozen paired training-fit diagnostic

[Results](SMALL_STATE_FIT.md). `scripts/eval_small_state_fit.py` generated48 sampled
training-pair outputs from the frozen latest adapter; guarded completed record prevents
rerun. `python3 scripts/report_small_state_fit.py` verifies hashes/exact training
membership and applies the completed review; compares against original held-out results.
Sampling seed610109,six pairs/family; same FP32/native chat/greedy96 settings.
All review complete,no GPU job pending. Results24/24 training versus5/24 held-out.

## Tracker-guided writer prototype

[Results and scope](TRACKER_GUIDED_WRITER.md). Deterministic CLI, no model call:

```sh
python3 scripts/tracker_guided_writer.py examples/tracker-writer-case.json --draft 'Mina pours one cup of mango juice for Reed.'
```

This invalid empty-jug pour falls back to verified refill-and-serve sentences.
Output labels `model` (accepted supplied draft) versus `deterministic_fallback`.
The word model labels accepted draft provenance in evaluation; CLI does not generate it.
`scripts/eval_tracker_writer.py` completed32 frozen generations; rerun guarded.
`python3 scripts/report_tracker_writer.py` reproduces the reviewed comparison.
`python3 -m unittest discover -s tests -p 'test_tracker_guided_writer.py'` runs9 checks.

## Versioned system prompts and model-backed tracked writer

[Comparison](WRITER_SYSTEM_PROMPT.md). `scripts/writer_prompts.py` owns the runtime
legacy/explicit instructions. Measured tracked-writer default is legacy; longer candidate
regressed on development cases. Actual model-backed command:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 python scripts/write_tracked_story.py examples/tracker-writer-case.json
```

`--prompt-version explicit` selects experimental instructions. Output keeps raw draft
and fallback attribution separate. This differs from deterministic `tracker_guided_writer.py`,
which checks a supplied draft without model inference. `ask_small_sft.py --task story`
accepts `--story-prompt legacy|explicit`; old checkpoint/default unchanged.
`python3 scripts/report_writer_prompt.py` reproduces the reviewed decision/policy.

## Larger writer comparison

[Completed results](LARGER_WRITER_COMPARISON.md). `scripts/build_larger_writer.py`
freezes16 fresh entity combinations; guarded against overwriting. Evaluation used
`TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 python scripts/eval_larger_writer.py --model small`
then a separate process with `--model large`. Both completed and refuse rerun.
`python3 scripts/report_larger_writer.py` verifies evidence and reproduces reviewed
gates. No runtime model selection changed. All32 outputs already reviewed.

## Critic experiment (resource stopped)

[Outcome](CRITIC_WRITER.md). `build_critic_writer.py` freezes16 fresh cases.
`eval_critic_writer.py --stage draft` stopped at driver cap; preserved evidence.
`eval_critic_writer_cache.py --stage draft|critic|revision` uses sequential fresh
processes with per-generation cache cleanup and the same pinned UV dependencies as
larger writer. Recovery draft completed; critic failed; revision must not be launched
under this stopped protocol. Existing records guard against reruns.
`python3 scripts/report_critic_writer.py` verifies and reproduces the partial outcome.
No training or default changes. All generated text already reviewed.

##11GiB critic retry (swap stopped)

`eval_critic_writer_11gib.py --stage critic|revision` uses the same pinned UV environment,
reuses completed cache-draft record, and writes separate11gib records. User-authorized
critic attempt stopped on swap growth; revision was not launched and must not be
launched under the stopped protocol. `python3 scripts/report_critic_writer_11gib.py`
verifies partial outcome and reproduces reviewed report. [Details](CRITIC_WRITER_11GIB.md).

## Lower-memory inference (completed)

[Results](CRITIC_WRITER_LOWMEM.md). `eval_critic_writer_lowmem.py --stage critic --smoke`
tested worst prior case, then separate `--stage critic` and `--stage revision` processes
used the pinned UV environment above. Completed records refuse overwrite. The runner
samples/clears unused MPS cache every8 generated tokens, retains live KV cache,
and samples again after each response. Same11GiB driver/8GiB RSS/128MiB swap guards.
`python3 scripts/report_critic_writer_lowmem.py` verifies artifacts and reproduces the
reviewed decision. Memory succeeded; criticism did not improve full-plan accuracy.

##1.7B verified-plan adapter (completed)

[Results](PLAN_SFT.md), [kept adapter](records/plan-sft-candidate.json).
Use pinned environment prefix:
`TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 python`.
Executed `scripts/build_plan_sft.py`, `scripts/train_plan_sft.py --phase smoke`,
`scripts/eval_plan_sft.py --arm parent`, `scripts/train_plan_sft.py --phase pilot`,
then `scripts/eval_plan_sft.py --arm adapter`. All completed and guarded against overwrite.
`python3 scripts/report_plan_sft.py` verifies evidence and reproduces the reviewed decision.
The candidate JSON locates adapter weights; existing general/tracked writer defaults
were not changed. Original final test remains closed. All80 outputs reviewed.

## Frozen adapter fresh confirmation

[Results](PLAN_SFT_CONFIRMATION.md). `scripts/build_plan_confirmation.py` freezes32
fresh task and8 prose cases. In pinned UV environment above, run
`scripts/eval_plan_confirmation.py --arm parent` then `--arm adapter` in separate
processes. These runs completed; overwrite guards apply. No training performed.
`python3 scripts/report_plan_confirmation.py` verifies hashes and reproduces reviewed
scores. Exact weights identified by `docs/records/plan-confirmation-candidate.json`.
Current runtime defaults unchanged; all80 outputs already reviewed.

## Optional confirmed1.7B writer

[Full commands and output interpretation](TRACKED_WRITER_USAGE.md).
Add `--writer plan-1.7b` to `scripts/write_tracked_story.py`; omit it to retain360M
small default. Example inputs: `examples/tracked-plan-location.json` (model accepted),
`examples/tracked-plan-ownership.json` (real model error, labelled fallback).
Three live CLI checks and9 guard tests passed; exact old default output preserved.

## Local tracking workbench

See [commands and review workflow](TRACKING_WORKBENCH.md) for offline reports,
sequential paired inference and typed-action checking. The original 1.7B writer
is now available through `write_tracked_story.py --writer parent-1.7b`; existing
`small` default and opt-in `plan-1.7b` adapter are preserved.

## Qwen reasoning experiment

[Protocol and isolated runtime commands](QWEN_REASONING.md). Use the pinned uv
overlay; do not upgrade the existing SmolLM2 runtime or run GPU jobs concurrently.
`run_qwen_reasoning_baseline.py` runs the remaining memory smoke and both baseline
arms sequentially after a completed thinking smoke. No training is launched by it.

The FP16 Qwen thinking baseline hit the swap guard. The active resource-safe
path is local4-bit MLX, with separate reports and unchanged memory caps:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
 --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
 python scripts/run_qwen_mlx_baseline.py --tag budget4096 --max-tokens 4096
```

This exact comparison has already been launched; do not restart it or overwrite
its records. The script refuses reused record names. Read RESUME for current
status. `eval_qwen_mlx.py` supports bounded per-arm evaluation; it does not train.

## Concise-reasoning QLoRA experiment

[Protocol and acceptance gates](QWEN_CONCISE_REASONING.md). Use the same isolated
MLX uv prefix above, replacing the final script/arguments. Never run concurrently.
Frozen dataset: `scripts/build_qwen_concise.py` (already built; refuses overwrite).
Order: `scripts/run_qwen_concise_eval.py --arm parent`, then
`scripts/train_qwen_concise.py --phase smoke`, then fresh
`scripts/train_qwen_concise.py --phase pilot`. Both training phases refuse reused
records; pilot requires successful smoke on the identical data hash.
Read the pilot record's `adapter` path, then run
`scripts/run_qwen_concise_eval.py --arm adapter --adapter PATH`.
Confirmation requires all predeclared gates; do not launch it automatically.
This changes adapter weights; parent quantized tensors must remain byte-identical.
No continuation from smoke, checkpoint selection, final-test access or RL.

This pilot and all development/regression/prose evaluations have completed and
failed the accuracy gates. Do not rerun their record names or launch confirmation.
`scripts/report_qwen_concise.py` verifies run/review hashes and records predeclared
gates; its development report already exists and refuses overwrite. Read the
[decision](records/qwen-concise-development-decision.json). Rejected adapter is
preserved for inspection; it is not the default or a recommended deployment.

## Verified stopping pairs

[Protocol](QWEN_STOPPING.md), [audited native-prefix examples](QWEN_STOPPING_TRAINING_SAMPLES.md).
Use the same isolated MLX uv prefix; exactly one GPU process at a time.
`build_qwen_stopping.py` freezes teacher inputs; `eval_qwen_stopping.py --arm parent
--split teacher` generates24 candidates. Both have already completed. Audited cuts
are stored in `data/qwen-stopping-v1/review.json`; `qwen_stopping_pairs.py` freezes
STOP/CONTINUE/prose training rows, with exact hash and token-boundary checks.
`train_qwen_stopping.py --phase smoke` must pass before `--phase pilot`.
Then `run_qwen_stopping_eval.py --arm adapter --adapter PATH` evaluates three splits
serially. All run names refuse overwrite. Do not rerun completed phases.
`report_qwen_stopping.py` requires hash-linked manual review records before
applying unchanged gates; confirmation is conditional on all development gates.
Read RESUME for current status; no automatic repeat or parameter sweep.

The verified-stopping smoke, pilot, all three adapter evaluations and development
report are now complete; candidate rejected. Do not launch confirmation or reuse
these output names. `probe_qwen_stopping.py --arm parent|adapter` ran sequentially
after evaluation as a training-context diagnostic, not a new accuracy benchmark.
[Results and limitations](QWEN_STOPPING.md). Both probe records are immutable.

## Local model tools

Read [MODEL_TOOLS.md](MODEL_TOOLS.md) for the six-tool catalog, bounded Qwen agent,
review/export procedure, recorded integration failures and memory limits.
`python3 scripts/use_model_tools.py --catalog` requires only the standard library.
`python3 scripts/use_model_tools.py --session demo-1 < examples/model-tools-demo.jsonl`
exercises all tools; choose a fresh session when repeating world initialization.
`python3 -m unittest discover -s tests -p test_model_tools.py` runs focused checks.
No automatic training follows collection or review.

## Frozen tool comparison

[Protocol](TOOL_COMPARISON.md) defines60 fresh development tasks and140 episodes.
`scripts/tool_eval_tasks.py` constructs and scores them; tests cross-check labels.
`scripts/run_tool_comparison.py --freeze` freezes data and source/protocol hashes
once. With the same pinned MLX uv prefix as the tool agent, run
`scripts/run_tool_comparison.py` once. It refuses a second attempt if its record
exists, enforces resource guards and saves progress after every episode.
`scripts/report_tool_comparison.py` verifies completed evidence and writes the
paired results once. Never reuse these development cases for training. Read the
current RESUME before launching anything: completed phases must not be repeated.

Tool comparison v1 and its report have completed. Do not repeat either command
against the existing record. [Results](TOOL_COMPARISON_RESULTS.md) distinguish
strict protocol failures from semantic examples and explain the next decision.

## Tracker-only interface investigation

[Results](TRACKING_INTERFACE_RESULTS.md) document the remaining model-use failure.
Use the pinned MLX prefix with `scripts/run_tool_agent.py --allowed world_state
--prompt 'STORY AND QUESTION'` to expose only the tracker. This is not reliable
production inference. `scripts/run_tracking_interface.py --freeze` and its run
have already completed; do not reuse their record names. Data construction is in
`scripts/tracking_interface_tasks.py`; tests in `tests/test_tracking_interface.py`.

## Host-managed tracking

[Guided tracker usage and results](GUIDED_TRACKER_RESULTS.md) describes the
backend-independent `run_guided(task,generate,toolbox)` API. It handles setup and
validation but the current model did not pass its usability evaluation.
`scripts/run_guided_tracker.py --freeze` and the matching pinned-MLX invocation
have already completed; do not rerun completed records. Fresh data generator:
`scripts/guided_tracker_tasks.py`. Tests:
`python3 -m unittest discover -s tests -p test_guided_tracker.py`.

## Tracker inference-mode diagnosis

[Results](TRACKER_DIAGNOSTIC_RESULTS.md) supersede an interpretation of prior
nonthinking failures as general interpreter inability. `diagnose_tracker_model.py`
completed its24-response replay and refuses reuse of its record. Native thinking
must have enough tokens and its closing delimiter must be separated from final
JSON. Do not enable thinking in a32token event budget. A fresh full-story validation
is still needed before changing deployment defaults.

## Native-thinking full-story validation

[Protocol](NATIVE_TRACKER_PROTOCOL.md) defines the fresh paired pilot. The new
`scripts/run_native_tracker.py` freezes its own source/data/protocol hashes and
refuses record reuse. It uses the pinned MLX prefix,2048tokens/event and20480/story,
with native final-answer separation in `scripts/native_final.py`. The shared
`scripts/guided_tracker.py` receives only the parsed final output; raw native text
is retained in generation logs. `scripts/report_native_tracker.py` checks event
fidelity and final answers before reporting gates. Consult RESUME for run status;
never repeat completed frozen phases.

The native tracker pilot and report are complete; do not rerun their frozen record
names. [Results](NATIVE_TRACKER_RESULTS.md):thinking10/20 correct whole stories,
nonthinking0/20;failed reliability gate. The operational settings are useful
research evidence,not a validated production tracker.

## Tracker response-budget diagnosis

`scripts/diagnose_tracker_budget.py` completed its8-case replay with the pinned
MLX runtime and refuses record reuse. [Results](TRACKER_BUDGET_RESULTS.md):all8
finished,6correct,with original prefixes preserved. This is isolated diagnosis;
whole-story4096token validation has not yet run. Do not repeat or overwrite records.

## Fresh4096-token story validation

[Protocol](NATIVE_TRACKER_4K_PROTOCOL.md) freezes20 new stories and a single native
thinking arm with4096tokens/event,40960/story and8192context guard. Runner:
`scripts/run_native_tracker_4k.py`; reporter:`scripts/report_native_tracker_4k.py`.
Use the established pinned MLX environment. Both refuse existing output records;
consult RESUME before running. Historical10/20 uses different stories,so it is
not a matched budget comparison. Exact event sequences remain part of the gate.

The fresh4K pilot and its report are complete. Do not repeat their frozen output
names. [Results](NATIVE_TRACKER_4K_RESULTS.md):18/20final rooms,12/20exact sequences,
zero response-length failures. Do not treat correct answers as proof of correct
world state. No further run was launched.

## Direct event pilot

[Protocol](DIRECT_EVENTS_PROTOCOL.md) fixes data and gates. Use the pinned MLX
runtime above. Training: `scripts/train_direct_events.py --phase smoke|pilot`.
Evaluation: `scripts/run_direct_event_eval.py --arm parent|adapter --split
development|heldout|stories|regression`; adapter requires `--adapter PATH` matching
the completed pilot record. Run serially; all runners refuse existing records.
Consult RESUME before launching anything.


The direct-event pilot is complete: [results](DIRECT_EVENTS_RESULTS.md). Do not
rerun its frozen record names. Candidate adapter is
`runs/direct-events-pilot-20260928T192203Z/adapter`, loaded with the original
`data/qwen3-reasoning-mlx4-v1` using MLX-LM's `adapter_path` argument. Keep native
thinking enabled. `direct_events.run_direct(task, generate, box)` is the host
interface: the callback receives messages and returns only the final JSON after
native thinking; the toolbox supplies world_state. Unsupported wording/malformed
or contradictory output stops before applying it. This is not a general chat
replacement. Reporter `scripts/report_direct_events.py` verified all frozen phases
and wrote `docs/records/direct-events-results.json`; it also refuses overwrite.


## Local tracker service

[CLI instructions](TRACKER_SERVICE.md) show preflight,ordinary runs,pause/resume
and the input/output contract. Use `scripts/track_story.py TASK --journal PATH`
with the pinned MLXruntime; `--check` validates without loading weights. Native
thinking remains enabled. Failed journals are terminal,completed journals replay
without inference,and output filenames must be new.

[Expansion results](TRACKER_EXPANSION_RESULTS.md):100-event scale passed,but new
room-name acceptance failed. Do not advertise general name/wording reliability.
Do not rerun frozen scale/acceptance/completion record names or automatically
retry rejected attempts. Keep the original narrow adapter and rejection safeguards.


## Independent variants and historical queries

[Usage](INDEPENDENT_TRACKER_USAGE.md) documents `scripts/track_variant.py --arm`
with explicit baseline/constrained/copy options and separate journals. Neither
variant replaces the default. Copy checkpoint is rejected for preservation losses;
constraints enforce complete role-valid entities but did not improve semantic score.
[Results](INDEPENDENT_TRACKER_RESULTS.md) contain the frozen comparison and caveats.

`query_history.py TASK --journal PATH --query JSON` is a read-only,model-free CLI
for at_step/before_step/previous_holder queries. HistoryTool binds file access on
the host and exposes typed queries to a model. Future steps beyond committed state
are refused. No journal migration is required. Completed evaluation record names
must not be rerun or overwritten.


## Model-chosen calculator/history tools

[Usage](TOOL_LEARNING_USAGE.md),[comparison results](TOOL_LEARNING_RESULTS.md).
`scripts/use_tool_learning.py` is an opt-in strict two-call runtime; baseline is
default. The separate trained branch improved calling but failed preservation and
clarification gates, so it remains experimental. `scripts/audit_tool_learning.py`
replays/rescores saved results without GPU; `scripts/report_tool_learning.py`
rebuilds the paired summary using the explicit saved prose review.


## Combined frozen adapters

[Usage](COMBINED_TOOLS_USAGE.md),[results](COMBINED_TOOLS_RESULTS.md).
`scripts/use_combined_tools.py` exposes the opt-in original-router/trained-tool
combination. It failed acceptance and is not the default. Use corrected summary
metrics; raw comparison counts predate the documented three-label correction.
`scripts/audit_combined_tools.py` verifies snapshots,labels,calls and adapter identity
without GPU. No further run is implied by these historical commands.


## Explicit caller modes

[Usage](EXPLICIT_MODES_USAGE.md), [results](EXPLICIT_MODES_RESULTS.md).
`use_explicit_modes.py --mode ordinary PROMPT` uses the original adapter.
`--mode tool --tool calculator PROMPT` uses the trained proposal plus exact host
rendering. History requires `--tool history --task PATH --journal PATH`.
Use the pinned MLX invocation in the usage page. This mode is opt-in:32/32complete
requests passed in the pilot,but ambiguity remained1/8. No new training/default
replacement. `audit_explicit_modes.py` replays saved evidence without GPU;
`report_explicit_modes.py` rebuilds the frozen comparison with its manual review.


## Project-memory prototype

See [the memory lesson](PROJECT_MEMORY.md) for time/correction semantics and limits.

```sh
.venv/bin/python scripts/query_project_memory.py examples/project-memory/notebook.json --subject Atlas --key owner --valid-on 2026-09-03 --known-on 2026-09-03
.venv/bin/python -m unittest discover -s tests -p test_project_memory.py -v
```

This reads structured fictional claims; no model is loaded.


## Model-integrated project memory

See [integration usage and partial pilot results](PROJECT_MEMORY_INTEGRATION.md).
`scripts/use_project_memory.py NOTEBOOK QUESTION` uses the pinned MLX runtime
listed there; default mode is memory, with optional `--mode raw`. The comparison
resource-stopped; do not silently restart the runner over completed cases.
CPU audit: `.venv/bin/python scripts/audit_project_memory.py runs/project-memory-20260930T122343744008Z`.

Project-memory CLI/evaluation now use a512MiB swap-growth guard under the
[user-authorized amendment](PROJECT_MEMORY_RESOURCE_AMENDMENT.md). Other runtime
callers retain128MiB. The allowance is printed in CLI/run metadata.


A continuation runner now exists: `scripts/continue_project_memory.py PARENT_RUN`.
It verifies the original prefix and copies completed outputs into a new snapshot.
The authorized512MiB restart also resource-stopped, with zero new outputs; do not
automatically rerun it. See [latest results](PROJECT_MEMORY_INTEGRATION.md).


As of October1, project-memory entry points allow2560MiB (2.5GiB) swap growth.
The48-slot comparison is complete and audited; do not restart completed slots.
See [latest results](PROJECT_MEMORY_INTEGRATION.md) for9/24 memory versus0/24 raw
and the failed reliability gates. The live continuation runner now deep-copies
inherited outputs; the original finalization-error snapshot stays unchanged.
