# Qwen verified stopping experiment

September 28, 2026. User authorized the next approach after rejecting concise
solution imitation. Start from the original hashed4-bit Qwen3-1.7B, never the
rejected adapter. No RL, automatic sweep, external training service or default change.

## Frozen protocol before teacher generation

Generate exactly24 fresh training candidates (8/family) using the harder task
constructor with indices1000–1007. Same native thinking template and sampling as
the baseline:seed42,temp0.6,top-p0.95,top-k20,4096token limit. No retries to rescue
failed traces. Exclude exact prompt/graph-query overlap with known development
and regression cases; confirmation/final tests stay unopened.

Only retain completed strictly correct teacher outputs with a manually audited
solution prefix. Preserve that prefix verbatim; no rewritten algorithm prose.
Audit required intermediate arithmetic, requested-object events, or route edges
and minimality. Reject unsupported/incorrect reasoning, even with a correct final
answer. Choose the earliest paragraph/sentence boundary with a complete verified
solution and one useful check if present, before redundant rechecking. Record the
exact character offset, prefix hash and review rationale. This is a single
unblinded external review, not proof of faithful internal reasoning.

For each accepted prefix, make two teacher-forced examples:
1. STOP: prompt + verified native reasoning prefix as context; train only the
   closing reasoning delimiter, correct final answer and end-of-turn token.
2. CONTINUE: same context ending64 reasoning tokens earlier; train the next64
   original reasoning tokens, without an EOS or closing delimiter target.
The earlier context must leave an actual solution step unfinished; audit this
boundary too. Prefix itself must be at least128 tokens; combined sequence at
most1536 tokens, no truncation. Require at least12 accepted pairs, at least3 per
family and varied prefix lengths; otherwise stop without training.
Add32 reviewed prose continuations from existing plan-SFT training data.
Neither evaluation answers nor evaluation reasoning enter training.

Train one fresh rank8 q/v LoRA (28layers,scale2,dropout0.05,FP32 adapters) for
three passes,at most240microbatches/60optimizer updates,batch1/accumulation4.
AdamW2e-5,weight decay0.01,clip global norm1,gradient checkpointing. Shuffle each
pass with seed42+epoch. Normalize partial final batches by actual count. Loss only
on continuation/closing/prose targets; reasoning context still participates in
backpropagation, so preservation is not guaranteed. No checkpoint selection.
Two-update longest-sequence resource smoke precedes a freshly initialized pilot.

## Frozen decision gates

Reuse saved parent outputs for harder24 (semantic22/24), original24 (21/24), and
8 prose cases (5/8). Generate adapter outputs with identical prompts/settings.
All gates from the prior efficiency experiment remain:
- Preserve every21 previously correct original answer.
- Correctly finish at least2 of3 original unfinished cases.
- Harder24 correctness at least22/24; no family loses more than1.
- At least40% lower median generated tokens on mutually correct harder cases,
  with at least8 matched cases. Report all-case tokens/time and unfinished counts.
- Prose loses at most1/8 and no systematic task-template leakage.
Only if all pass, evaluate unchanged parent and final adapter on48 reserved
confirmation cases; require no net accuracy loss,40% lower matched-correct median
tokens and no increase in unfinished answers. Check training overlap before use.
No promotion without confirmation. These reused development cases are not blind.

## Resource and integrity limits

One GPU process at a time. Same isolated MLX0.29.3/mlx-lm0.28.3/transformers4.51.3.
11GiB allocator,8GiB RSS,128MiB new system-wide swap; stop on any breach, nonfinite
loss or gradient. Teacher/evaluation processes30min,smoke5min,pilot45min. No cap
increases or automatic recovery. Hash source,data,review,base and adapter; assert
frozen tensors unchanged, adapter changed, saved tensors reload exactly. Preserve
all outcomes. No commits or pushes. Existing final test remains unopened.

## Pre-training audit

Parent teacher generation completed22/24 correct final answers; only12 solution
prefixes accepted (6 arithmetic,3 tracking,3 planning). Ten correct-final traces
were still rejected for flawed/incomplete intermediate work or no safe cut.
Each accepted prefix and CONTINUE boundary was manually inspected. The tracking
prefixes include complete ordered events; some establish the final state through
that event sequence rather than a separate conclusion sentence. One arithmetic
prefix has an ordinal typo but correct calculations and operation order.

The56-example dataset contains12 STOP,12 CONTINUE and32 prose rows. Three passes
mean168microbatches/42optimizer updates. Native opening `<think>` text is preserved;
the previous short-template targets omitted it. Together with changed objective,
data and learning rate, this makes a recipe comparison rather than a controlled
single-factor causal ablation. Review remains unblinded; all exclusions are saved.

## Evaluation-time diagnostic note

A generated answer closed its reasoning block but then repeated room names until
the output limit. Reports therefore count any token-limit termination as unfinished,
even after `</think>`; a focused regression test covers this. No accuracy gate was
relaxed. After observing residual repetition, a small teacher-forced training-context
loss probe was added to distinguish fitting the supplied prefixes from generating
successful reasoning independently. It does not select checkpoints, update weights,
change acceptance gates or establish held-out performance. Run only after the main
GPU evaluation completes without resource failure.

## Completed result — rejected, September28

[Decision](records/qwen-stopping-development-decision.json),
[final-answer excerpts and prose reviews](QWEN_STOPPING_DEVELOPMENT_SAMPLES.md),
[audited training examples](QWEN_STOPPING_TRAINING_SAMPLES.md),
[training record](records/qwen-stopping-training-pilot.json).

| Check | Frozen parent | Verified-stopping adapter |
| --- | ---: | ---: |
| Harder development semantic accuracy |22/24|21/24|
| Harder arithmetic |8/8|8/8|
| Harder route planning |7/8|7/8|
| Harder object tracking |7/8|6/8|
| Original regression accuracy |21/24|22/24|
| Combined task accuracy |43/48|43/48|
| Original unfinished responses |3|1|
| Harder unfinished responses |1|2|
| Manual prose retention |5/8|4/8|

Two original unfinished cases repaired (planning0006 and arithmetic0000); one
previously correct original tracking case regressed. On harder data, one planning
case repaired and two old correct cases regressed. One tracking response ended
reasoning then repeated room names in its final answer until the4096-token limit.
This is counted as unfinished, not rescued as a formatting issue.

On20 mutually correct harder cases, median tokens1483→1552 (4.7% increase).
On20 mutually correct original cases,1129.5→1177.5 (4.2% increase). All-case original
median fell1457.5→1235, but that is partly a change in which formerly unfinished
cases now complete; it does not establish faster solving on matched correct cases.
All24 harder generation399.4→503.2seconds; original377.6→424.2seconds. Timing includes
adapter/runtime overhead and separate runs; token counts are the primary efficiency
measure. Prose review is subjective and permissive about awkward style; no claim
of general language retention follows from these eight cases.

Failed gates: preserve every prior correct case, no harder accuracy loss, and40%
matched-correct token reduction. Candidate rejected; reserved48 confirmation and
original final test remain unopened. No promotion or automatic continuation.

42optimizer updates/168microbatches over56examples in148.3seconds.1,605,632FP32
adapter parameters changed. Frozen parent fingerprint unchanged; saved tensors
reload exactly. Longest training sequence1063tokens,peak MLX active2.543GiB,
RSS1.429GiB,no positive swap growth. All GPU jobs finished.23 focused tests pass.

## Post-hoc training-context diagnostic

[Parent probe](records/qwen-stopping-parent-training-probe.json) and
[adapter probe](records/qwen-stopping-adapter-training-probe.json) evaluate the same
12STOP and12CONTINUE training targets without updates or sampling. Mean per-example
target negative log likelihood (lower is better):

| Training target | Parent | Adapter |
| --- | ---: | ---: |
| STOP closure + correct answer |5.1499|1.4179|
| CONTINUE native next64tokens |0.1918|0.2063|

The model fit the supplied closing/completion targets much better, while continuation
target loss rose slightly. That did not translate to reliable independent stopping.
This supports a narrow training-fit versus free-generation gap; it does not isolate
its cause. Only12 audited traces, single seed, changed recipe components, reused
unblinded development cases, and no independent confirmation. Neither successful
RL nor a general reasoning improvement was demonstrated.

## Next task and limits

Keep the original parent. Do not continue either rejected adapter or repeat the same
small supervised recipe. Before another weight update, design a bounded experiment
using freshly generated model attempts, with programmatic correctness/completion
labels and a new held-out set. Audit whether successful and failed attempts provide
useful contrast before considering reward-based training. This is a proposed data
and feasibility step, not evidence that RL or more data will succeed; no such run
has been started. No commits/pushes; ignored weights and data remain local.
