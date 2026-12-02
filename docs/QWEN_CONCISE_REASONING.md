# Qwen concise-reasoning adaptation

September28,2026. User explicitly approved addressing repetitive reasoning that
prevents final answers. This is a new efficiency-and-correctness experiment, not
lowering the old four-answer accuracy-gain gate. No automatic training sweeps/RL.

## Frozen objective and gates, before new inference/training

Train one QLoRA adapter on the same hashed local4-bit Qwen3-1.7B. Teach finite
checked solutions, ending the reasoning block and giving a final answer. No forced
inference-time closure, injected answers, repetition penalties or model fallback.
Same native thinking template,seed42,temp.6/top-p.95/top-k20,4096output ceiling.

384 new reasoning examples:128 each explicit object relocation,4–6 sequential
integer operations,shortest directed paths through6–7nodes. Route targets expose
BFS frontiers and a valid shortest path; equal shortest routes require choosing
one, not rechecking forever. Targets use only generated training problems; none
are distilled from evaluation traces. Add64 previously reviewed short prose
training continuations in non-thinking mode to reduce language regression.
One pass448examples,batch1/accumulation4=112optimizer updates,AdamW5e-5 (weight decay0.01),
rank8 q/v projections in28layers,scale2,dropout.05,gradient checkpointing,
clip global gradient norm1. FP32 adapters/frozen4-bit parent. No checkpoint selection.
Max768training tokens,no truncation. Two-update longest-example resource smoke,
then fresh initialization for pilot; smoke weights are never continued.

New24 development problems (8/family) with longer events/operations and larger
route graphs, plus original24 as regression set. Eight existing unused retention
prompts evaluated in non-thinking mode with256-token ceiling; manual unblinded
semantic/readability review. Freeze all inputs before baseline inference. Score
final answers independently, report strict formatting separately from semantic
correctness. Preserve original24 parent outputs; new parent inference only on
new24 and retention8. No blanket concise prompt is added to either model.

Candidate must satisfy ALL:
- Preserve every previously correct original24 thinking answer (21 cases).
- Correctly finish at least2 of3 formerly unfinished cases within4096tokens.
- New24 semantic correctness at least frozen parent; no family loses more than1.
- At least40% lower median generated tokens on mutually correct new24 cases,
  with at least8 such cases; report all-case latency/tokens/truncation as well.
- Retention score loses at most1/8, with no systematic task-template leakage.

Only if all gates pass, evaluate parent and final adapter on48 existing reserved
confirmation tasks. Require no net correctness loss, at least40% lower median
matched-correct tokens, and no increase in unfinished responses. This is a narrow
candidate decision, not general language or reasoning proof. One seed; no RL.

## Resources and integrity

MLX0.29.3/mlx-lm0.28.3/transformers4.51.3 isolated environment.11GiB MLX allocator,
8GiB RSS,128MiB new system swap; stop on breach/nonfinite loss or gradients.
One GPU job at a time.5min training-smoke,45min pilot,30min per evaluation process.
Check every training microbatch and every8 generated tokens; source,protocol,data,
base/adapter hashes saved. Frozen base fingerprint unchanged; adapter fingerprint
must change and saved tensors reload exactly. No paid compute, base replacement,
existing final-test access or automatic recovery sweep. On failure preserve artifacts.

Pre-training token audit:448 examples,maximum203 tokens including prompt;
minimum20 target tokens. Actual native tokenizer used; no truncated examples.
Optimizer weight decay0.01 was recorded explicitly before training; evaluation
gates and data were unchanged after baseline inference started.

## Measured outcome — candidate rejected

[Decision and verified input hashes](records/qwen-concise-development-decision.json),
[all compared final answers and prose](QWEN_CONCISE_DEVELOPMENT_SAMPLES.md),
[training record](records/qwen-concise-training-pilot.json).

| Evaluation | Frozen parent | Concise adapter |
| --- | ---: | ---: |
| Harder development semantic correct |22/24|15/24|
| Harder development strict format + correct |21/24|15/24|
| Arithmetic |8/8|6/8|
| Directed shortest routes |7/8|1/8|
| Object tracking |7/8|8/8|
| Original regression semantic correct |21/24|20/24|
| Original unfinished answers |3|0|
| New development unfinished answers |1|0|
| Manual prose retention |5/8|5/8|

Two original unfinished planning cases became correct. The third (arithmetic)
now finishes but computes207−7 as199. Three previously correct original answers
regressed. On harder cases there was one fix and eight regressions. Some generated
BFS frontiers invent edges, fail to stop at the first destination depth, or disagree
with their own final route. Correct-looking algorithm prose is not execution.

Across14 mutually correct harder cases, median tokens1390.5→54.5 (96.1% reduction).
All24 harder cases: median1594→75, generation399.4→22.8seconds. These speed gains
come with a material accuracy loss; they are not a successful model improvement.
Old24 generation377.6→19.8seconds, also with regressions. Prose5/8→5/8 does not mean
identical abilities: adapter invents a picnic time/location and gives one sentence
where two were requested. Prose review is small, subjective and unblinded.

One pass448 examples,112updates,211.7seconds.1,605,632FP32 LoRA parameters changed;
frozen parent tensor fingerprint unchanged. Saved adapter tensors reload exactly,
and all evaluated adapter runs load the same SHA256 in fresh processes.
Peak training MLX active1.590GiB,RSS1.429GiB,zero new system swap. Smoke also passed.
18 generator/scorer/target-mask/report tests pass. Existing Torch runtime unchanged.

Failed gates: preserve every prior correct case; no harder-set accuracy loss;
no family loses more than one. Passed: repair two unfinished cases, token reduction,
and narrow prose retention. No reserved48 confirmation run, no original final-test
access, no default replacement, no further training. Rejected adapter is preserved
at `runs/qwen-concise-pilot-20260928T124953Z/adapter`, not promoted. No jobs pending.

## Interpretation and next task

This experiment demonstrates controllable response length and cheap local adapter
training, not improved reasoning reliability. Low training loss did not establish
held-out computation ability. The outputs suggest learning a short solution template
without reliably executing it; a single run cannot isolate whether trace style,
coverage, update strength or loss of useful checking caused the regressions.

Do not continue this compressed adapter or automatically sweep training settings.
The next concrete task is to design and audit a stopping-only curriculum from the
original parent's independently verified successful reasoning: retain useful
intermediate checks and teach completion after a valid solution, with varied trace
lengths. Define that data and its accuracy-preservation test before authorizing a
new run. This is a hypothesis, not a promise that more data or RL will fix it.
