# Small reasoning model experiment

Approved September 27, 2026. Begin with Qwen/Qwen3-1.7B revision
70d244cc86ccca08cf5af4e1e306ecf908b1ad5e, not another tiny randomly initialized GPT.
No supplied gold state/plan at inference; no fallback credit or RL in stage 1.

## Completed first-stage result

**A small thinking model runs locally, and thinking improved final-answer accuracy
on this bounded suite. No local fine-tuning or RL has been performed.**

| Final-answer semantic correctness | Direct | Thinking |
|---|---:|---:|
| Explicit object relocation |3/8|8/8|
| Sequential arithmetic |7/8|7/8|
| Shortest directed routes |6/8|6/8|
| Total |16/24|21/24|

Same local4-bit Qwen3-1.7B weights, same24 prompts, same seed/sampling,4096-token
ceiling in both modes. Six semantic fixes and one regression; the regression is
an unfinished thinking response where direct supplied a valid shortest route.
Strict output-format scores were12/24 and21/24; four valid direct routes used
Markdown bold. Manual final-answer review credits these, never tool fallback.
All21 completed thinking responses correct; three reached4096 tokens without
finishing. Their working text included candidate answers but no delivered final
answer, so they remain failures. Some thoughts repeat or dither; this is not a
certification of faithful or efficient internal reasoning.

Generation across24 cases:27.1sec direct versus377.6sec thinking (~14x longer).
Thinking generated41,129 tokens versus2,653. Peak MLX active+cache1.617GiB,
peak active1.594GiB,peak RSS1.320GiB,no new swap. Memory metrics are MLX allocator
measurements, not the same accounting as PyTorch driver allocation.

The1536-token run had10 unfinished thinking responses;4096 reduced that to3.
All48 original token prefixes (24 per mode) exactly reproduced in the larger-budget
run. Completed direct responses were identical. This was extra computation on
the same sampled trajectories, not selecting a better retry. The earlier FP16
thinking run stopped on the system-swap guard; do not pool its incomplete scores.

**Training decision: deferred.** The better frozen mode now scores21/24, leaving
only3 possible gains; our predeclared adapter gate requires4. The proposed2,400
training examples are easier than these evaluation tasks. Training them now would
not supply a convincing test of improved reasoning. Keep the48-case confirmation
set reserved. Next define a harder, useful task suite and a separate concise-
reasoning objective before any adapter run; do not quietly lower the gate.

This is one small synthetic suite and one sampling seed, not general intelligence
or proof that we trained a reasoning model ourselves. Gains concentrated in
tracking/instruction following; arithmetic and planning totals did not improve.
Tracking is direct object relocation, not ownership, containment or arbitrary prose.
The shared instruction mentions route formatting for all task families; several
direct failures supplied ambiguous lists of rooms. Those are real answer failures,
but the test does not isolate pure state calculation from instruction following.

[Decision and semantic evidence](records/qwen-reasoning-decision.json),
[paired strict metrics and resource evidence](records/qwen-mlx-budget4096-comparison.json),
[all48 final answers](QWEN_REASONING_SAMPLES.md),
[FP16 resource stop](records/qwen-fp16-resource-stop.json).
Nine meaningful generator/scorer tests pass; answers independently cross-checked
on all2,400 training candidates and24 development cases. Existing model checkpoints
and original final test untouched. No jobs pending, no paid compute or uploads.

## Fixed first-stage protocol

24 development problems: eight each object-location updates, sequential integer
arithmetic, shortest directed routes. Training candidates: 2,400 examples (800 per
family). A separate 48-case confirmation set is generated and reserved. Training
tracking has two objects/4–7 events; held out has three/9–12. Arithmetic goes from
2–3 to4–5 operations; planning from four to six nodes. Exact prompt overlap is
excluded; shared primitives are intended. This is a bounded synthetic capability
study, not a broad intelligence benchmark. No hidden existing final test is used.

Compare the same frozen weights, thinking on/off, temperature0.6/top-p0.95/top-k20,
seed42 per case, maximum1,536 generated tokens in both modes. Same sampling avoids
confounding mode with decoder settings; these are publisher thinking settings,
not publisher's separate non-thinking defaults. No greedy thinking. Final answers
are scored outside the thinking block; missing/ambiguous answers and truncation
are reported, not silently repaired. Every valid shortest route accepted.
A single stochastic sample per case is only a screening result.

Memory pilot uses two development examples in each mode; these are included in
the subsequent complete baseline, not independent evidence. At most60min per
24-case baseline arm (first smoke measured roughly7 tokens/sec; smoke retains30min); token-interval cleanup every8 tokens.11GiB driver,8GiB RSS,128MiB
new swap guards; stop on resource failure. Longer generation can hit the budget:
if over25% of thinking answers are truncated, do not interpret the run as a clean
reasoning-capability comparison or proceed automatically to training.

## Conditional adaptation stage

Only after complete resource-safe baseline and data review: one fresh LoRA adapter,
rank8 q/v projections, FP16 frozen base/FP32 trainable weights, checkpointing,
batch1 and accumulation4,AdamW5e-5,one pass/600updates,maximum768tokens per training
example; no truncation. Two-update longest-example smoke before a fresh pilot.
Maximum2hours for pilot, no automatic continuation or sweeps. Checked synthetic
working records provide supervision; this is not distillation from a frontier
teacher and does not establish faithfulness of natural-language reasoning.
Training should be deferred if baseline leaves no meaningful improvement room,
memory/time fails, or the candidate targets do not fit the declared length.

Compare adapter on the same development tasks and a frozen language-retention
set before opening confirmation. Candidate gate: at least4 additional correct
answers out of24 over the better frozen mode, no task family drops more than1/8,
and no clear retention regression. Predeclare the retention prompts before any
training. Confirmation then uses48 untouched tasks, paired original/adapter,
requiring a positive overall gain and no family regression. No default promotion
based only on training loss. RL remains a later decision, not an automatic step.

## Environment and commands

Separate uv overlay: torch2.6.0,transformers4.51.3,peft0.15.2,accelerate1.6.0.
Existing project lockfile/runtime unchanged. Model uses no remote code. Download
verifies upstream sizes/LFS hashes and records all local hashes. Pin source/data
and protocol snapshots in each new run. Stage1 command:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.51.3 \
 --with peft==0.15.2 --with accelerate==1.6.0 \
 python scripts/eval_qwen_reasoning.py --mode thinking --limit 2 --tag smoke
```

Use `--mode direct` for the paired arm, `--limit 24 --tag baseline` for complete
baseline. Both share the same output ceiling and exact-answer scoring.

Baseline uses `--seconds 3600`; the ceiling was set from resource-smoke throughput before the complete baseline, without changing prompts or scoring.

Smoke review found a scorer defect: `KITCHEN` was rejected for `kitchen`. Room matching now ignores case; original smoke outputs are preserved and rescored in a separate audit. This was fixed before full baseline inference and covered by a regression test.

The adapter must beat the better frozen mode, not merely repair a weaker thinking arm. This comparison rule was clarified after the two-case smoke, before complete baseline results.

## Controlled resource recovery: MLX4-bit

FP16 direct completed24 cases (18 strict,20 semantic). Thinking stopped in case3
after system swap grew145.56MiB, despite driver peak4.382GiB and RSS3.310GiB.
No OOM; cannot attribute system-wide swap entirely to model. No training launched.
Original failed artifacts preserved.

One controlled recovery, not a parameter sweep: convert the same pinned weights
locally to MLX4-bit/group64 using mlx-lm0.28.3,mlx0.29.3,transformers4.51.3.
Quantization changes weights numerically; it is a separate baseline. Same24
cases,seed42,temperature.6/top-p.95/top-k20,1536-token ceiling. MLX RNG differs
from PyTorch; do not attribute cross-runtime quality differences solely to precision.
Two-case thinking smoke, then both full arms in fresh sequential processes.
Same11GiB driver-equivalent allocator budget,8GiB RSS and128MiB swap-growth
guards. MLX measures active+cached allocations, not exactly PyTorch driver memory;
report metric names explicitly.30-minute cap per arm. No further recovery if it
fails. No adapter training before a complete comparison.

## Predeclared adequate-budget comparison

The MLX1536-token thinking run already exceeded the25% truncation gate by case19
(7 cases unfinished); do not train from that incomplete quality comparison. The
low-memory runtime is stable and approximately100tokens/sec. One further
comparison changes ONLY the output ceiling to4096 for both modes, same24 cases
and same seed/sampling. Record as `qwen-mlx-budget4096`, separate from baseline.
No dataset changes, answer-based retries or checkpoint changes.30-minute cap
per arm and previous memory guards retained. No further ceiling adjustment in
this phase. This tests practical performance with a usable reasoning budget;
4096 still is not an unlimited assessment of model capability.

The1536-token MLX comparison completed without resource errors: direct12/24
strict (16/24 after final-answer semantic review),thinking14/24 strict with10/24
unfinished. All14 completed thinking answers were correct; the missing answers
are budget failures, not established wrong completed solutions. Full results:
[1536-token comparison](records/qwen-mlx-baseline-comparison.json).
The4096-token comparison completed; see outcome above. No training started.

## Sources

- [Qwen3-1.7B publisher model card](https://huggingface.co/Qwen/Qwen3-1.7B): native thinking mode and sampling guidance.
- [Qwen3 official repository](https://github.com/QwenLM/Qwen3): Apple Silicon MLX support.
- [MLX-LM](https://github.com/ml-explore/mlx-lm): local conversion, quantized inference and streaming generation.
