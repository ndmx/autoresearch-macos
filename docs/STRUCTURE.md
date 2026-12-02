# Project structure and ownership

Reviewed September 25, 2026 against two needs: learning through small controlled
experiments and preserving reproducible language-model training evidence.

## Current arrangement

```text
AGENTS.md                      Entry instructions for a new coding session
README.md                      Human entry point and project overview
program.md                     Experiment discipline and reporting requirements
docs/
  RESUME.md                    Current stopping point and next task (replace as work advances)
  STRUCTURE.md                 File ownership and organization decisions
  PROJECT.md                   Append-only chronological account
  GUIDE.md                     Operating commands and procedures
  records/                     Small provenance, audit, and result records
lessons/
  README.md                    Learning track and its boundaries
  01_state_and_rules.ipynb      Predict/run/explain lesson with executed outputs
  mini_world.py                Ground-truth simulator used by the lesson and tests
analysis.ipynb                 Analysis of saved language-model experiments
train.py                       Network, optimization, and training loop
prepare.py                     Legacy loader, tokenizer, and BPB evaluation
run_support.py                 Configuration validation and checkpoint helpers
document_data.py               Intact-record mixed-corpus loader
mini_world_data.py             Answer-only examples, batching, and greedy generation
mini_world_memory.py           Measured phase-boundary MPS cache cleanup
experiment.json                Reconstructed-v1 baseline configuration
experiments/                   Named configurations and previous comparison batches
scripts/                       Dataset builds, audits, run control, and inference sampling
tests/                         Automated checks for runtime and data behavior
data/                          Local versioned corpora and tokenizer caches (ignored)
runs/                          Local immutable run snapshots and weights (ignored)
kjv.csv, EN-English/            User-supplied Bible source files (ignored)
pyproject.toml, uv.lock         Dependencies and reproducible environment
```

## Assessment and changes

The main boundaries already fit the work. Lessons are distinct from training
analysis; source code is distinct from generated corpora and run evidence. No
empty top-level directories were found. Keep the compact root modules in place:
runner snapshots and tokenizer provenance depend on their paths/content, so a
package migration would add disruption without a demonstrated need.

The actual gaps were session continuity and contradictory instructions. Added
`AGENTS.md`, the current handoff, and this map; updated `program.md` to reflect the
learning objective rather than automatically chasing BPB over 100+ cycles. The
root agent instructions are explicitly exempted from the existing Git ignore
rule. They must still be committed in a future requested commit to travel with a
clone.

## Where future work belongs

| New work | Location and rule |
| --- | --- |
| Lesson 2 and later | Numbered notebooks in `lessons/`, linked from its README |
| Simulator extensions | `lessons/mini_world.py`, with rule checks in `tests/` |
| Mini-world dataset builder | `scripts/build_mini_world.py`; imports the simulator |
| Generated dataset | `data/mini-world-v1/`; seed, split rules, and hashes in manifest |
| Carrier setup-order variant | `scripts/build_carrier_orders.py`; `docs/CARRIER_ORDERS.md` protocol; immutable `data/carrier-orders-v1/` outputs |
| Explicit state supervision | `tracking_state.py` for targets/scoring; `training_continuation.py` for resumable state; `scripts/train_tracking_state.py` for bounded snapshots |
| Event-by-event trace supervision | `tracking_trace.py` for targets/scoring; `scripts/build_tracking_trace_pack.py` for training-only export; `scripts/train_tracking_trace.py` for snapshots and bounded decoding |
| One-event transition supervision | `tracking_transition.py` for transitions, overlap audit and own-state rollout; `scripts/build_tracking_transition_pack.py` and `scripts/train_tracking_transition.py` for exports and runs |
| Entity-memory architecture | `entity_tracker.py` for typed neural updates/readout; `scripts/train_entity_tracker.py` for CPU snapshots; `scripts/report_entity_tracker.py` for replay verification |
| Frozen entity stress evaluation | `entity_stress.py` for legal long-story generation and own-state rollout; `scripts/evaluate_entity_stress.py` for immutable evaluation snapshots; `scripts/verify_entity_stress.py` for audits |
| Behavioral evaluator | `scripts/evaluate_mini_world.py`; reports per-category accuracy |
| Specialist configuration | `experiments/mini-world-v1.json`; separate from mixed-corpus settings |
| Specialist training runner | `scripts/train_mini_world.py`; copies inputs/source and bounds each run |
| Training output | `runs/` through a provenance-preserving runner; do not overwrite prior runs |
| Small evaluation records | `docs/records/`; avoid copying checkpoints or full datasets here |

Dataset generation, evaluation, and the specialist training adapter now exist. Do not create
empty placeholder directories just to make the tree look complete.

## Persistence boundaries

Versioned documentation should explain how artifacts were produced; local
artifacts supply exact evidence. Preserve both. Ignored files survive a new local
session but are not a Git backup. The external interactive watch-it-learn HTML
is optional: its source measurements are already saved in `docs/records/`.

The two KJV files are a known duplicate input. The builder ingests the designated
copy once. Retaining user-supplied originals is preferable to moving/deleting them
solely for tidiness. Revisit a raw-input directory only when its import paths and
provenance records can be updated deliberately.

## Curated language experiments

- `curated_tracking.py`: authored phrasing, simulator-checked paired datasets,
  extraction interface and own-state hybrid inference.
- `scripts/run_curated_tracking.py`: bounded three-arm specialist snapshots;
  `scripts/report_curated_tracking.py`: hashes, replay and score verification.
- `docs/CURATED_TRACKING.md`: predeclared protocol and measured interpretation.
- `scripts/build_small_language_curriculum.py`: bounded source download and
  versioned candidate mixture for the separate 20M track.
- `scripts/verify_small_language_curriculum.py`: deterministic record/token checks;
  `docs/SMALL_LANGUAGE_CURRICULUM.md`: source, scope, limitations and next comparison.
- `scripts/continue_curated_tracking.py`: separate bounded continuation adapter;
  inherits immutable parent source/data and preserves complete training state.
- `scripts/report_curated_continuation.py`: parent/snapshot checks, update/token
  accounting, numerical equivalence and saved-score verification.
- `docs/CURATED_CONTINUATION.md`: fixed comparison, verification amendments/results.
- `extraction_language.py`: authored phrase families, unchanged training
  trajectories, fresh evaluation and visible-text-only inference inputs.
- `scripts/run_extraction_language.py`: fresh matched extractor runs and baseline
  evaluation; reuses the unchanged original training loop through an adapter.
- `scripts/report_extraction_language.py`: source/data/budget checks and full
  hybrid replay; `docs/EXTRACTION_LANGUAGE.md` records the protocol/results.
- `structured_extraction.py`: visible-mention inputs, learned action and argument
  pointer heads, batching/inference and field-level scores.
- `scripts/run_structured_extraction.py`: bounded fresh structured-model snapshots,
  unchanged data and saved generative comparison; full development reload check.
- `scripts/report_structured_extraction.py`: provenance, batch/optimizer accounting,
  field/story scores and tracker replay; `docs/STRUCTURED_EXTRACTION.md` protocol.
- `entity_swap_diagnostic.py`: complete finite wording/entity grid and controlled
  correctness-flip blocks; no training interface.
- `scripts/evaluate_entity_swaps.py`: immutable frozen evaluation snapshots and
  verification; `docs/ENTITY_SWAP_DIAGNOSTIC.md` predeclared scope and findings.
- `balanced_extraction.py`: deterministic entity/context substitutions within
  fixed training action/template occurrences and held-out confirmation wording.
- `scripts/run_balanced_extraction.py`: fresh data-only adapter around the unchanged
  structured training loop; balanced-event and original-story scores kept separate.
- `scripts/report_balanced_extraction.py`: provenance/exposure/score verification;
  `docs/BALANCED_EXTRACTION.md` fixes the protocol and records results.
- `docs/RESEARCH_DECISION.md`: selected objective, consolidated evidence, retained
  baselines, proposed success thresholds and stopping rules; supersedes older
  next-experiment suggestions. `docs/records/research-decision.json` pins references
  and verified hashes without changing model files.
- `drop_tracker.py`: separate626-parameter canonical tracker extension, legal
  local-transition training table and fixed drop-story generator. Original
  `entity_tracker.py` and simulator remain unchanged.
- `scripts/run_drop_tracker.py`: bounded warm-start training, retention controls
  and full inference verification; `docs/DROP_TRACKING.md` contract/results.
- `scripts/track_canonical.py`, `examples/drop-story.txt`: user-facing local
  inference command and worked legal story; no simulator in inference.
- `multi_object_tracker.py`: one-to-four independent object memories sharing the
  frozen drop tracker; deterministic routing, no simulator in inference.
- `multi_object_data.py`: fixed legal stress cases, simulator labels, per-object
  and non-interference scores; `tests/test_multi_object_tracker.py` focused checks.
- `scripts/evaluate_multi_objects.py`: immutable frozen evaluation, projection /
  renaming controls and full replay verification. `docs/MULTI_OBJECT_TRACKING.md`
  states the scope and separates engineered routing from learned transitions.
- `scripts/track_objects.py`, `examples/four-objects.txt`: runnable multi-object CLI
  and example; retains the previous one-object interface.

## Matched larger-model corpus pilot

`scripts/run_language_comparison.py` owns bounded matched-token snapshots;
`scripts/report_language_comparison.py` owns independent checkpoint replay and
score audits. Protocol and editorial policy: [LANGUAGE_COMPARISON.md](LANGUAGE_COMPARISON.md).
These use the original GPT/optimizer and intact-record loader; they do not modify
the specialist or its frozen tracking engine.

## Answer-focused objective experiment

`answer_focus.py` stores loss metadata without changing token streams and computes
the focused objective. `scripts/run_answer_focus.py` creates bounded warm-start
snapshots; `scripts/report_answer_focus.py` verifies streams, checkpoints and gates.
[Protocol](ANSWER_FOCUS.md). Completed corpus-comparison source/snapshots remain intact.

## Broader story data and scale experiment

`scripts/build_story_scale.py` owns bounded source windows, filters and exact lexical
near-deduplication; `scripts/verify_story_scale.py` regenerates selection/splits/tokens.
`story_scale_eval.py` defines frozen common losses, QA probes and story prompts;
`scripts/run_story_scale.py` trains matched corpora to two fixed checkpoints;
`scripts/report_story_scale.py` audits/replays results. [Protocol](STORY_SCALE.md).

`scripts/decide_story_scale.py` applies the declared gates to the separately saved
review and verified results; `scripts/plot_story_scale.py` renders measured training
and held-out loss curves. Neither starts training.


## Frozen story decoding

`story_decoding.py`: explicit nucleus sampling and repeated4-gram metrics.
`experiments/story-decoding-v1.json`: frozen prompts, parents and decoding settings.
`scripts/run_story_decoding.py`: provenance snapshots, generation and checkpoint replay.
`scripts/report_story_decoding.py`: independent repetition audit and fixed gates.
`tests/test_story_decoding.py`: sampler correctness, RNG and MPS regression checks.
[Protocol](STORY_DECODING.md); [complete readable sample set](STORY_DECODING_SAMPLES.md).


## Broader-story continuation

`story_continuation.py`: explicit LR restart, exact optimizer-state fingerprint.
`scripts/run_story_continuation.py`: bounded training, state/data continuation and
parent reproduction. `scripts/report_story_continuation.py`: independent full-stream,
optimizer counter and checkpoint replay audit. [Protocol](STORY_CONTINUATION.md).

`scripts/decide_story_continuation.py` applies both-seed quality/loss gates to the
saved review; [complete sample archive](STORY_CONTINUATION_SAMPLES.md) includes all
parent/final outputs rather than selecting favorable examples.


## Embedding precision comparison

`embedding_precision.py` owns explicit embedding dtype changes, restored-state
checks and same-gradient FP32 shadow audits. `precision_eval.py` evaluates the two
fixed story streams. `scripts/run_embedding_precision.py` runs bounded paired
branches; `scripts/report_embedding_precision.py` independently replays audits
and final outputs; `scripts/decide_embedding_precision.py` applies frozen gates.
[Protocol/results](EMBEDDING_PRECISION.md), [complete samples](EMBEDDING_PRECISION_SAMPLES.md)
and `docs/records/embedding-precision-*.json` preserve the evidence. Historical
checkpoints must be loaded using their recorded embedding precision.


## Checked short continuations

`short_continuations.py`: legal world transitions, authored templates, held-out
character-triple splits and masked mixed batches. `short_continuation_eval.py`:
conditional-loss preferences, short generation, and broad-story retention.
`scripts/build_short_continuations.py` creates/verifies the versioned local pack;
`scripts/run_short_continuations.py` runs bounded paired BF16 fine-tuning;
`scripts/report_short_continuations.py` verifies provenance and checkpoint replay;
`scripts/decide_short_continuations.py` applies the predeclared gates. See the
[protocol](SHORT_CONTINUATIONS.md) and `docs/records/short-continuations-*.json`.


## Prose dataset and model-size comparison

`prose_scale.py`: protected-validation near-overlap index and size configurations.
`prose_eval.py`: shared held-out losses and fresh/old prose generations.
`scripts/build_prose_scale.py`: pinned range download,200,000-record selection and
full token-cache regeneration. `scripts/run_prose_scale.py`: fresh paired-size
training snapshots; `scripts/report_prose_scale.py`: stream/checkpoint/inference
verification; `scripts/decide_prose_scale.py`: frozen size/quality gates and all-sample
archive. Configuration in `experiments/prose-scale-v1.json`; [protocol](PROSE_SCALE.md).


## Published TinyStories reference

`scripts/eval_tinystories_reference.py`: pinned local checkpoint, native-tokenizer
generation, no-cache replay, unchanged-weight verification and immutable run snapshots.
`scripts/report_tinystories_reference.py`: provenance checks, rubric aggregation,
fixed gates and all-sample archive. [Protocol/results](TINYSTORIES_REFERENCE.md);
`docs/records/tinystories-reference-*.json` holds evidence. Downloaded assets live
under ignored `data/tinystories-reference-v1`; no changes to custom model training.


The larger published reference has separate immutable evidence and bounded scripts:
`scripts/eval_tinystories_larger_reference.py` and
`scripts/report_tinystories_larger_reference.py`. Assets under ignored
`data/tinystories-larger-reference-v1`, records `docs/records/tinystories-larger-reference-*.json`,
and [protocol/results](TINYSTORIES_LARGER_REFERENCE.md). Earlier reference is untouched.


## Stronger general-language reference

`scripts/download_smollm2_reference.py`: pinned artifact downloader/checksums.
`scripts/eval_smollm2_reference.py`: bounded native-chat MPS inference, memory/time,
weight fingerprints, cached replay and no-cache token audit. `scripts/report_smollm2_reference.py`:
fixed quality/comfort gates and sample archive. Ignored assets under
`data/smollm2-reference-v1`, evidence `docs/records/smollm2-reference-*.json`;
[results and architecture](SMOLLM2_REFERENCE.md). No custom training-model changes.

SmolLM2 adaptation: `scripts/build_smollm2_lora_data.py` owns paired data assembly;
`scripts/train_smollm2_lora.py` owns the smoke/pilot; `scripts/report_smollm2_lora.py`
owns scoring; `scripts/check_smollm2_lora_reload.py` verifies serialized usability.
[Protocol/results](SMOLLM2_LORA.md), records and ignored run adapters preserve evidence.

Second-seed comparison uses `scripts/report_smollm2_lora_confirmation.py` with
the original frozen scorer, and `scripts/check_smollm2_lora_seed43_reload.py`.
Seed43 records and samples remain separate from the first-pilot artifacts.

Revised-data comparison: `build_smollm2_lora_mix.py`, `train_smollm2_lora_mix.py`,
`report_smollm2_lora_mix.py`, `check_smollm2_lora_mix_reload.py`, and
`audit_smollm2_lora_mix_tokens.py` live in `scripts/`; [protocol](SMOLLM2_LORA_MIX.md)
and separate mix records retain both negative and positive seed outcomes.

Three-stage continuation workflow: `diagnose_smollm2_fit.py` and
`report_smollm2_fit.py`; `build_smollm2_confirmation.py` and
`continue_smollm2_lora.py`; `verify_smollm2_continuation.py` and
`report_smollm2_continuation.py` under `scripts/`. [Protocol](SMOLLM2_NEXT_THREE.md)
and separate records retain diagnostic evidence, continuations and fresh confirmation.

Frozen stress workflow: `scripts/build_smollm2_stress.py` owns legal matched data;
`scripts/eval_smollm2_stress.py` runs order→length→objects serially with frozen
adapters; `scripts/report_smollm2_stress.py` reports matched invariance and whole-world
scores using the existing scorer. [Protocol/results](SMOLLM2_STRESS.md), separate
stress records and sample archives retain all outcomes. Coverage audit is posthoc.

Query-role comparison: `scripts/build_smollm2_query_balance.py`,
`train_smollm2_query_balance.py`, `eval_smollm2_query_balance.py`, and
`report_smollm2_query_balance.py`; [results](SMOLLM2_QUERY_BALANCE.md), frozen
query records and samples. Existing scorer reused. Small architecture config in
`experiments/smollm2-style-20m.json`, bounded runner `scripts/smoke_smollm2_style.py`,
[protocol/results](SMOLLM2_STYLE_SMALL.md); this is separate from LoRA adaptation.

Pretrained small-model SFT: `scripts/download_small_sft.py` pins the360M parent;
`build_small_sft.py` freezes mixture/splits; `train_small_sft.py` runs smoke/pilot;
`finish_small_sft.py` waits for successful completion then runs `eval_small_sft.py`
and `report_small_sft.py`. `ask_small_sft.py` loads the selected checkpoint for use.
[Protocol](SMALL_PRETRAINED_SFT.md), `small-sft-*` records and ignored model/run paths
are distinct from earlier SmolLM2-1.7B experiments. Automatic scoring cannot replace
the separately recorded story review.

Current360M recovery variant uses `train_small_sft_fixed.py`,
`finish_small_sft_fixed.py`, `eval_small_sft_fixed.py`, `report_small_sft_fixed.py`
and `small-sft-fp32-*` records. FP16 original/fixed/stable attempts are preserved
failures; completed run source snapshots identify their exact old code. Padding
FP32 diagnostic lives in `scripts/check_small_sft_padding_fp32.py` and its record.

- `scripts/*small_prose_repair.py`: frozen reviewed-data builder, bounded FP32 continuation,
  fresh frozen evaluation and gated report. `docs/SMALL_PROSE_REPAIR.md` owns protocol/results;
  `docs/SMALL_PROSE_REPAIR_TARGETS.md` exposes all32 templates; records/runs retain provenance.

- `scripts/*small_prose_coverage.py`: expanded64-template builder, guarded2400-update
  FP32 continuation, fresh evaluation, scoring and serial supervisor. Protocol in
  `docs/SMALL_PROSE_COVERAGE.md`; live phase/PID/status in the coverage pipeline record.

- `scripts/*small_state_pairs.py`: four-family state checker/data builder, bounded
  continuation, paired/retention evaluation, joint-pair reporter and serial supervisor.
  `tests/test_small_state_pairs*.py` checks impossible actions, pair scoring and lifecycle.
  `docs/SMALL_STATE_PAIRS.md` owns the frozen protocol; corresponding records/logs own status.

- `scripts/eval_small_state_fit.py` and `report_small_state_fit.py`: frozen training-pair
  diagnostic; `docs/SMALL_STATE_FIT.md`,matching records and samples own its completed results.

- `scripts/tracker_guided_writer.py`: deterministic structured tracker/planner and
  closed-language guard/fallback CLI. `build_tracker_writer.py`, `eval_tracker_writer.py`,
  `report_tracker_writer.py` own frozen comparison. `docs/TRACKER_GUIDED_WRITER.md`
  and matching records/samples distinguish raw model quality from fallback results.

- `scripts/writer_prompts.py`: shared versioned runtime system instructions;
  `write_tracked_story.py`: model-backed structured writer. `eval_writer_prompt.py`
  and `report_writer_prompt.py`: frozen system-only comparison and default policy.
  `docs/WRITER_SYSTEM_PROMPT.md` owns results and commands.

Larger-writer comparison uses `scripts/build_larger_writer.py`,
`eval_larger_writer.py`, `report_larger_writer.py`; protocol and reviewed samples
live in `docs/LARGER_WRITER*.md`, provenance/review/decision in `docs/records/`,
immutable inference snapshots in `runs/larger-writer-{small,large}-*`.

Critic experiment: `scripts/build_critic_writer.py`, `eval_critic_writer.py`,
`eval_critic_writer_cache.py`, `report_critic_writer.py`; `docs/CRITIC_WRITER*.md`
and `docs/records/critic-writer-*.json`. Failed and successful stage snapshots remain
under `runs/critic-writer-*`; no revision artifact exists because memory gate stopped it.

Authorized11GiB retry: `scripts/eval_critic_writer_11gib.py`,
`report_critic_writer_11gib.py`, `docs/CRITIC_WRITER_11GIB*.md` and separate
`docs/records/critic-writer-11gib-*.json`. Critic failed on swap; no revision artifact.

Lower-memory completion: `scripts/eval_critic_writer_lowmem.py` and
`report_critic_writer_lowmem.py`; `docs/CRITIC_WRITER_LOWMEM*.md`,
`docs/records/critic-writer-lowmem-*.json`. Smoke,critic,revision snapshots separate.

Verified-plan SFT: `scripts/build_plan_sft.py`, `train_plan_sft.py`,
`eval_plan_sft.py`, `report_plan_sft.py`; `docs/PLAN_SFT*.md` and
`docs/records/plan-sft-*.json`. Candidate record resolves exact local adapter.
Training snapshots retain inherited `smollm2-lora-seed42-*` directory naming;
records/data/source distinguish this new experiment. Evaluation uses `plan-sft-eval-*`.

Fresh confirmation: `scripts/build_plan_confirmation.py`, `eval_plan_confirmation.py`,
`report_plan_confirmation.py`; `docs/PLAN_SFT_CONFIRMATION*.md`,
`docs/records/plan-confirmation-*.json`, immutable `runs/plan-confirmation-eval-*`.
Reuses exact trained adapter; no new training checkpoint.

Runtime optional writer remains in `scripts/write_tracked_story.py`; model selection
resolves provenance records, while `tracker_guided_writer.py` owns validation/fallback.
Usage: `docs/TRACKED_WRITER_USAGE.md`; examples under `examples/tracked-plan-*.json`;
live integration evidence in `docs/records/tracked-writer-integration.json`.

## Tracking workbench

`scripts/tracking_workbench.py` owns batch report generation, event replay and
typed-action validation. `workbench/viewer.html` owns the self-contained browser
viewer and manual review export. `examples/workbench-*` holds reusable smoke
inputs; `tests/test_tracking_workbench.py` checks report and validation behavior.
Completed batches stay under `runs/`; `runs/workbench-preview/` is a mutable local
viewer preview, not an immutable experiment. [Usage](TRACKING_WORKBENCH.md).

## Qwen reasoning experiment

`scripts/qwen_reasoning_data.py` owns task generation and exact-answer scoring;
`eval_qwen_reasoning.py` owns isolated frozen-model evaluation;
`run_qwen_reasoning_baseline.py` runs paired arms serially;
`report_qwen_reasoning.py` compares completed records. Downloaded checkpoint and
task splits live under `data/qwen3-reasoning-v1` and `data/qwen-reasoning-tasks-v1`.
No sharing of the older runtime or mutable completed run snapshots.

`convert_qwen_mlx.py` creates a separately hashed4-bit derivative without modifying
the original download. `eval_qwen_mlx.py` and `run_qwen_mlx_baseline.py` own the
resource-guarded Apple-native comparison. All these are inference tools, not
training loops. `data/qwen3-reasoning-mlx4-v1` contains the local derivative.

Concise adaptation: `build_qwen_concise.py` owns checked short targets and harder
development data; `train_qwen_concise.py` owns bounded QLoRA smoke/pilot;
`eval_qwen_concise.py` and `run_qwen_concise_eval.py` own paired guarded evaluation.
Data: `data/qwen-concise-v1`; adapters stay inside their immutable `runs/` directory.
[Protocol](QWEN_CONCISE_REASONING.md), records prefixed `qwen-concise-`, tests in
`tests/test_qwen_concise.py`. No changes to the story workbench runtime.

`report_qwen_concise.py` verifies immutable run/review hashes and calculates
predeclared gates; `test_qwen_concise_report.py` checks semantic-versus-format
scoring and matched-correct token comparisons.

Verified stopping: `build_qwen_stopping.py` freezes fresh teacher inputs;
`qwen_stopping_pairs.py` builds selectively masked native-prefix pairs;
`train_qwen_stopping.py` owns the guarded three-pass pilot;
`eval_qwen_stopping.py` / `run_qwen_stopping_eval.py` own inference;
`report_qwen_stopping.py` owns hash-verified gate reporting. Data and reviews under
`data/qwen-stopping-v1`, evidence records prefixed `qwen-stopping-`, immutable
artifacts in `runs/`. [Protocol](QWEN_STOPPING.md). Original concise artifacts intact.

`probe_qwen_stopping.py` measures teacher-forced training-target loss in fresh
parent/adapter processes with the same resource limits. It does not train or score
new task accuracy. Training examples and run summaries are linked from QWEN_STOPPING.

## Local tool interface

[MODEL_TOOLS.md](MODEL_TOOLS.md) owns the tool contract and integration evidence.
`scripts/model_tools.py` implements deterministic operations and SQLite state;
`scripts/tool_agent.py` supplies a backend-independent bounded JSON loop.
`scripts/use_model_tools.py` is the direct CLI and operator review/export boundary;
`scripts/run_tool_agent.py` loads the original parent with resource guards.
`examples/model-tools-demo.jsonl` covers all six tools; `tests/test_model_tools.py`
covers correctness and isolation. Persistent state and model traces belong in
ignored `runs/`, with compact provenance in `docs/records/`.

The frozen tool comparison uses `scripts/tool_eval_tasks.py`,
`scripts/run_tool_comparison.py` and `scripts/report_tool_comparison.py`.
`docs/TOOL_COMPARISON.md` is the pre-run protocol and remains unchanged after
launch. `data/tool-comparison-v1/` holds ignored frozen tasks/source hashes;
`docs/records/tool-comparison-v1*.json` links the run and paired results.

Tracker interface correction: `scripts/tracking_interface_tasks.py` constructs
fresh cases; `scripts/run_tracking_interface.py` compares catalog versions with
tracker-only access. Frozen protocol/results live in
[TRACKING_INTERFACE_RESULTS.md](TRACKING_INTERFACE_RESULTS.md) and linked records.

Host-managed tracking lives in `scripts/guided_tracker.py`; its callback interface
is independent of MLX. `guided_tracker_tasks.py` and `run_guided_tracker.py` own
the frozen pilot; `tests/test_guided_tracker.py` checks orchestration and failure
behavior. [Results](GUIDED_TRACKER_RESULTS.md) record the failed model validation.

`scripts/diagnose_tracker_model.py` owns the bounded mode replay; scoring tests
are `tests/test_tracker_diagnostic.py`. Frozen protocol and diagnosis are linked
from [TRACKER_DIAGNOSTIC_RESULTS.md](TRACKER_DIAGNOSTIC_RESULTS.md).

Native thinking pilot: `scripts/native_tracker_tasks.py`,
`scripts/run_native_tracker.py`, `scripts/native_final.py` and
`scripts/report_native_tracker.py`. [Protocol](NATIVE_TRACKER_PROTOCOL.md) is frozen
before inference; `tests/test_native_tracker.py` checks final-output boundaries
and dataset construction. Previous runners remain as historical experiments.

`scripts/diagnose_tracker_budget.py` replays the8timed-out event prompts once.
[TRACKER_BUDGET_RESULTS.md](TRACKER_BUDGET_RESULTS.md) links frozen protocol,run
provenance and results;prior full-story evidence remains unchanged.

Fresh4K validation: `scripts/native_tracker_4k_tasks.py`,
`scripts/run_native_tracker_4k.py`, `scripts/report_native_tracker_4k.py`,
`tests/test_native_tracker_4k.py`. [Protocol](NATIVE_TRACKER_4K_PROTOCOL.md) is
immutable after launch; prior native-mode and timeout replay artifacts stay intact.

Direct extraction: `scripts/direct_events.py` owns strict JSON and rejection-only
controlled-sentence validation. `direct_event_data.py` freezes separate data;
`train_direct_events.py` trains a fresh guarded adapter; `run_direct_event_eval.py`
measures parent/adapter events, stories, and preservation separately.
See [frozen protocol](DIRECT_EVENTS_PROTOCOL.md) and `tests/test_direct_events.py`.

`scripts/report_direct_events.py` verifies run/data/source hashes, paired scores,
state prefixes and preservation gates. [Results](DIRECT_EVENTS_RESULTS.md) and
`docs/records/direct-events-results.json` record the accepted controlled-grammar
candidate; ignored run directories hold adapter tensors and raw generations.


Controlled tracking service: `scripts/tracker_service.py` validates tasks/events,
streams the simulator and produces typed answers/evidence. `tracker_journal.py`
owns atomic locked resume; `tracker_runtime.py` owns pinned inference/caps;
`track_story.py` is the localCLI. `tracker_expansion_data.py` freezes scale/fresh
cases. `run_tracker_scale.py`, `run_tracker_acceptance.py`, and the one-off
`finish_tracker_acceptance.py` own preserved evaluation runs;
`report_tracker_expansion.py` verifies evidence. Tests:`tests/test_tracker_service.py`.
[Usage](TRACKER_SERVICE.md),[results](TRACKER_EXPANSION_RESULTS.md). Previous
`direct_events.py` and completed snapshots remain unchanged.


Independent additions: `entity_constraints.py` owns final-answer token tries;
`independent_runtime.py` and `track_variant.py` expose explicit baseline/constrained/
copy arms without changing the old CLI. `copying_data.py`,`train_copying.py`,
`run_independent_tracker.py`,`report_independent_tracker.py` own frozen data,
training and comparisons. `tracker_history.py` and `query_history.py` own read-only
historical state and the bound model-tool API. Tests: `test_entity_constraints.py`
and `test_tracker_history.py`. [Results](INDEPENDENT_TRACKER_RESULTS.md),
[usage](INDEPENDENT_TRACKER_USAGE.md). Rejected copy weights stay in ignored runs.


## Tool-use learning experiment

`scripts/tool_learning.py` owns the action contract and bounded host loop;
`tool_learning_data.py` generates checked trajectories and synthetic journal
fixtures; `tool_learning_runtime.py` loads either frozen comparison arm.
`train_tool_learning.py`, `run_tool_learning.py`, `report_tool_learning.py` and
`audit_tool_learning.py` own training, measurement, reporting and replay checks.
`use_tool_learning.py` provides opt-in use. Tests are in `tests/test_tool_learning.py`.
[Protocol](TOOL_LEARNING_PROTOCOL.md),[results](TOOL_LEARNING_RESULTS.md),
[usage](TOOL_LEARNING_USAGE.md),`docs/records/tool-learning-*` hold decisions/evidence.
Ignored artifacts live in `data/tool-learning-v1` and `runs/tool-learning-*`.


## Combined frozen-adapter experiment

`scripts/combined_tools.py`: routing and exact result rendering.
`scripts/combined_runtime.py`: one-base verified adapter switching.
`scripts/combined_tools_data.py`: fresh paired-world fixtures.
`run_combined_tools.py`, `report_combined_tools.py`, `audit_combined_tools.py`:
evaluation,corrected reporting and read-only replay.
`use_combined_tools.py`: opt-in CLI. `tests/test_combined_tools.py`: runtime tests.
[Protocol](COMBINED_TOOLS_PROTOCOL.md),[results](COMBINED_TOOLS_RESULTS.md),
[usage](COMBINED_TOOLS_USAGE.md),`docs/records/combined-tools-*` record the decision
and explicit label correction. Ignored artifacts: `data/combined-tools-v1`,
`runs/combined-tools-*`. Original datasets and completed runs are preserved.


## Explicit mode interface and experiment

`scripts/explicit_modes.py` owns the caller contract, proposal checks and dispatch;
`use_explicit_modes.py` is the CLI. `explicit_modes_data.py` generates fresh cases
and independently derives history references. `run_explicit_modes.py`,
`report_explicit_modes.py`, `audit_explicit_modes.py` own comparison/report/replay.
`tests/test_explicit_modes.py` covers dispatch, required fields and gold references.
[Protocol](EXPLICIT_MODES_PROTOCOL.md), [results](EXPLICIT_MODES_RESULTS.md),
[usage](EXPLICIT_MODES_USAGE.md), `docs/records/explicit-modes-*` retain evidence.
Ignored artifacts are in `data/explicit-modes-v1` and `runs/explicit-modes-*`.


## Project-memory integration

`project_memory.py` owns deterministic temporal claims. `scripts/memory_agent.py`
owns strict model calls and exact rendering; `scripts/use_project_memory.py` is
the opt-in CLI. `project_memory_data.py` authors fixed pilot data,
`run_project_memory.py` snapshots paired inference, and `audit_project_memory.py`
replays recorded outputs with frozen source. Protocol/results live in
`docs/PROJECT_MEMORY_INTEGRATION*.md`; no existing model defaults change.
