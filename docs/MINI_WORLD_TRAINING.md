# Miniature-world answer-only training v1

## Hypothesis and criteria, fixed before the first run

A small causal GPT trained on simulator-labelled story/question/answer examples
can learn this controlled task. This is a separate fresh specialist, not a
continuation or a controlled comparison with the mixed-corpus checkpoint.

Configuration: [mini-world-v1.json](../experiments/mini-world-v1.json). Reuse the
existing 8,192-token BPE tokenizer with a pinned SHA-256 and the GPT implementation
in `train.py`: two layers, width 128, two attention/KV heads, full causal attention,
512-token context, float32 parameters, softcap 15, no label smoothing or dropout.
AdamW uses learning rate 0.001, zero weight decay, gradient clipping at 1.0,
batches of 16 stories, and seed 42. Optimizer and scale differ from the mixed
baseline; its MATRIX_LR is unchanged. No pretrained weights are loaded.

The prompt contains only a fixed instruction, story, and question. The target is
space-prefixed answer text plus `<|reserved_1|>` as an explicit end marker.
Prompt and padding targets use ignore index -1. Each final prompt token predicts
the first answer token; subsequent answer tokens predict the next, ending at the
end marker. Mean cross-entropy averages supervised tokens, so multi-token answers
receive more weight than single-token answers. Right padding cannot influence
preceding causal positions. Stories never share a context row. Shuffle each epoch
with a local seeded RNG; do not drop the last partial batch.

Inference is greedy over the entire vocabulary, stopping at the end marker or
eight new tokens. No answer-choice restriction or reference answer is supplied.
The tokenizer encodes prompt and target separately with the same boundary used at
inference. Training and development preflight reserves all eight generation slots
and rejects oversized examples without truncation. It does not open final test.
Training prompts max at 146 tokens, development at 325, both under context 512.

1. **Smoke:** two training examples per answer (eight total), at most 200 updates
   or 60 training seconds. Pass only if exact accuracy on those same eight examples
   is at least 87.5% and fixed-probe answer loss falls to half its initial value.
   This is a memorization/pipeline check, never a generalization measurement.
2. **First full run, only after smoke passes:** all 1,200 training examples, at most
   2,000 updates or 300 training seconds. Evaluate all 400 development examples
   before and after training. Success requires at least 80% separately on familiar,
   reserved-pair, and long categories, and 90% on unknown. Compare to the frozen
   training-majority baseline (25.5% development overall), and report failures.
3. Use the final checkpoint, without selecting an intermediate checkpoint on dev.
   No automatic hyperparameter search. Leave final test unscored, even if the
   development criterion passes; discuss the evidence and limitations first.

Training wall time includes synchronized updates; evaluation and saving are extra.
A supervisor limits the process to the training allowance plus 180 seconds, with
up to 30 seconds to stop before killing it. Timing may overshoot one update.
Save finite loss history, exact predictions, initial/final metrics, training IDs,
source/config/data/tokenizer hashes and copies, runtime, checkpoint hash, MPS
allocated and driver memory at completion, and strict reload prediction checks.
Memory readings are end-of-run readings, not sampled peaks. MPS results need not
be bitwise deterministic across hardware/software despite recorded seeds.

Run snapshots are immutable after completion. This runner has no interruption
resume support; a failed run is retained and any retry gets a new directory. The
checkpoint is for inference, not optimizer-state recovery.

## Commands

```sh
uv run --frozen python scripts/train_mini_world.py --check
uv run --frozen python scripts/train_mini_world.py --smoke
uv run --frozen python scripts/train_mini_world.py
```

The last command is deliberate full training. Each training invocation creates a
new directory under `runs/` and prints its path. The configuration is snapshotted
as `mini-world-config.json`; `experiment.json` is copied only because the reused
GPT module loads its baseline globals at import. The specialist explicitly sets
its own softcap and label smoothing. `train.py`'s original training loop never runs.

## First measured results — September 25, 2026

The 3,539,012-parameter model passed the tiny memorization check: 8/8 correct after
200 updates (9.29 seconds), answer loss 9.00845 → 0.01411. The full run reached its
2,000-update cap in 140.51 training seconds. Initial development exact accuracy
was 0%; final was 55.5%. No checkpoint selection or additional training occurred.

| Development category | Correct / total | Model accuracy | Majority baseline | Target |
| --- | --- | --- | --- | --- |
| Familiar | 56/100 | 56% | 39% | 80% |
| Reserved pickup pair | 52/100 | 52% | 33% | 80% |
| Long | 14/100 | 14% | 30% | 80% |
| Unknown | 100/100 | 100% | 0% | 90% |
| Overall | 222/400 | 55.5% | 25.5% | All category thresholds must pass |

**The development criterion failed.** This is a functional training pipeline and
a weak first specialist, not reliable object tracking. In 63/100 long stories,
the model predicted `unknown` despite sufficient information. Every prediction
was a valid answer word; formatting does not explain the failures. Unknown-story
success is limited by the easy absence cue in this dataset. A length-related
failure is a hypothesis for targeted diagnosis, not an established mechanism.

All 55 tests passed. Saved source/input/result/checkpoint checksums and independent
rescoring passed. Strict checkpoint reload reproduced greedy answers on eight
smoke and sixteen full-run examples. Final test was not opened by the runner or
scored. Run snapshots: `runs/mini-world-smoke-20260925T091149Z-998e5b` and
`runs/mini-world-train-20260925T091214Z-698bc1`.

Full-run end-of-run MPS driver allocation was 14,057,357,312 bytes (~13.09 GiB),
while live tensor allocation was 107,855,872 bytes (~103 MiB). Driver allocation
includes non-live-tensor resources/caching; these readings do not measure peaks
or establish the exact source. Investigate this gap before scaling on the 16 GB
machine. The run completed without a reported memory error.

Evidence: [smoke record](records/mini-world-smoke.json),
[training record](records/mini-world-first-training.json), and
[first correct/incorrect examples per category](records/mini-world-first-errors.json).
Next: trace a long-story error and design a controlled development diagnostic.

## Follow-up memory diagnostic — September 25, 2026

A separate bounded diagnostic replayed initial untrained development evaluation,
performed 200 temporary training updates, loaded the original saved checkpoint,
repeated development evaluation with/without cache clearing, and deleted models.
Original completed snapshots and trained weights were not changed.

| Measurement | Driver GiB | Live tensor MiB |
| --- | ---: | ---: |
| Fresh model | 0.06 | 14.75 |
| After initial untrained evaluation | 10.88 | 14.75 |
| After 200 training updates | 12.60 | 72.80 |
| Clear cache, optimizer still live | 5.55 | 72.80 |
| Release optimizer and clear again | 2.50 | 14.75 |
| Saved-model evaluation | 5.51 | 14.75 |
| Repeat without cache clearing | 5.37 | 14.75 |
| Clear evaluation cache | 2.32 | 14.75 |
| Evaluate again after clearing | 5.37 | 14.75 |
| Delete both models and clear cache | 2.28 | 0 |

The cache-only intervention reclaimed about 7.05 GiB without changing live tensor
allocation. Repeated evaluation did not show monotonic growth across these passes.
All 400 saved-model answers matched the original in each of three passes.
The residual 2.28 GiB cannot be assigned to a particular framework resource from
these counters alone; this is not proof that no leak exists. A subsequent fresh
process reported zero tensor bytes and 393,216 driver bytes.

Initial untrained generation ran 200 forwards across 50 input shapes, versus
87 forwards / 27 shapes for each trained-model evaluation. Longer generation and
shape-dependent caches are plausible contributors, but were not isolated as
causes in a controlled comparison. Hooks synchronized allocations and may alter
timing. Samples are not continuous peaks, resident-memory readings, or evidence
about indefinite training. The 200-update probe is shorter than the full run.

Diagnostic: `mini-world-memory-20260925T092139Z-c2c6bc`, 73.09 seconds. Source,
input, and result checksums verified. All 56 repository tests passed, including
a regression ensuring the measurement hook leaves outputs and gradients intact.
An initial hook bug was corrected before the successful diagnostic; the failed
snapshot remains preserved. No final-test data was read and no temporary weights
were saved. See [portable measurements](records/mini-world-memory.json).

The training runner now performs measured cleanup at phase boundaries. It clears
cache after initial evaluation; releases optimizer, gradients, and batch/probe
tensors after training; releases the original model after saving its checkpoint;
and releases the reloaded model after verification. Each cleanup records allocation
before and after in `memory_phases`. No changes to training updates, prompts,
loss, decoding, or model architecture were made. Completed snapshots stay frozen.

Verification: the updated-runner smoke `mini-world-smoke-20260925T092606Z-840b4e`
passed 8/8 after 200 steps (7.30 seconds), matching prior smoke predictions and
ending with zero live GPU tensors and 105,611,264 driver bytes. All 56 tests passed.
The cleanup diagnostic `mini-world-memory-20260925T092628Z-4fbfb4` used the same
helper and verified all 400 original predictions in three passes. After 200 updates,
driver allocation was 4,902,453,248 bytes (4.57 GiB), versus 13,523,845,120 bytes
(12.60 GiB) in the prior diagnostic. Initial evaluation still reached 10.88 GiB;
cleanup reduced it to 0.82 GiB before training. Final residual allocation after
all-model cleanup remained 2.28 GiB in that diagnostic. This improves phase
retention, not the initial evaluation spike or a proven full-run peak bound.

Source/input/result hashes verified. No final-test data was opened or original
weights modified. See [cleanup evidence](records/mini-world-cleanup.json).
