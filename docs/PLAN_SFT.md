# Verified-plan1.7B adapter experiment

September27,2026. User approves targeted supervised fine-tuning with checked examples,
ordinary prose mixture, memory smoke and reserved comparison. This teaches realization
of supplied verified plans, not autonomous tracking. Simulator/planner remain authored.

Original SmolLM2-1.7B-Instruct FP16 frozen base, fresh q/v LoRA r8 alpha16 dropout.05,
FP32 adapters, AdamW2e-4, gradient checkpointing, batch1 accumulation2, clipping1,
seed42,160 updates, one shuffled pass over256 task rows plus64 existing reviewed
short-prose rows. Answer-only loss, native chat, EOS targets, max384 tokens with no
truncation. Smoke2 updates on longest training row, then fresh pilot initialization.
No continuation of earlier adapters, sweep or checkpoint selection.

128 contrasting training pairs; every target parses and executes to goal; wrong
branch target must fail. Four families,16 training names and two items per family.
32 reserved task cases (16 pairs), distinct names/items; half use changed sentence
structure.8 new ordinary prose prompts, reviewed for readable coherent continuation
and prompt/goal consistency. No train/evaluation exact-prompt overlap; rule families
shared. Small synthetic evaluation, not broad generalization proof. Original final
test stays unopened. Freeze all data and gates before generating evaluation outputs.

Same frozen parent and final adapter each generate32 task+8 prose outputs greedy96;
review all80. Task primary full-plan compliance; also strict canonical parser scores
are diagnostic, not a replacement for semantic review. Gate: adapter full-plan>=24/32
and gain>=8, prose coherent/prompt-consistent count loses at most1/8. All clauses and
actors required; no extra actions. Report paired and wording-split results. Single
unblinded Codex review. Adapter remains candidate until gate passed; no default switch.

User-authorized11GiB driver,8GiB peak RSS,128MiB swap growth caps;5min smoke/45min
pilot. Check after forward/backward/optimizer and clear unused cache between micro
batches. One model at a time. Inference cleanup every8 tokens. Stop on nonfinite
loss/gradient or resource failure; no automatic recovery sweep. Save immutable source,
protocol,data,losses,adapter and hashes; verify frozen base unchanged, adapter changed,
and saved tensors equal live adapter. Check reload in fresh evaluation process.

## Completed outcome

User prediction: improve plan-following while preserving prose. All80 outputs reviewed.

| Measure | Parent | Final adapter |
|---|---:|---:|
| Full-plan correctness |15/32|27/32|
| Both branches correct |3/16|12/16|
| Familiar wording, new entities |8/16|16/16|
| Changed wording, new entities |7/16|11/16|
| Prose coherence and prompt consistency |6/8|7/8|
| Canonical grammar acceptance (diagnostic) |0/32|26/32|

Frozen aggregate gates pass:>=24 correct,>=8 gain,and prose decline no more than1.
14 failures repaired,2 successes regressed. Supply7→6/8,location3→8/8,ownership4→8/8,
tools1→5/8. Remaining errors: invented three-cup oat-milk refill; water substituted for
tea; sharing one whisk/marker instead of equipping both. All5 in changed-wording group.
Parent had1 truncated output,adapter0; truncated output counted as failure.

Keep adapter as bounded-task candidate,not global default. Authoritative facts/plan
are supplied in both training and evaluation, so this primarily learns faithful
realization of a plan. It does not establish autonomous tracking or broad intelligence.
Single seed, small synthetic set, single unblinded review. Prose8 is a limited retention
check, not proof broad language ability remains intact. No evaluated task names/items
appear in the64 prose training samples. Templates and rules remain shared.

Smoke2 updates on longest row: peak4.271GiB,finite gradients/loss,changed adapter,
unchanged base. Fresh pilot160 updates/320 examples,one shuffled pass,353.1s,
peak driver6.239GiB,no new swap. Actual max training sequence210 tokens (limit384).
1,572,864 trainable parameters. Verified immutable base hash,changed adapter hash,
saved/live exact tensors; final evaluation reloads saved adapter in fresh process.
Parent/adapter inference peaks4.553/4.497GiB,no new swap; inference cleanup every8 tokens.
Source/data/protocol/model/output hashes verified.9 tracker tests pass,scripts compile.
Earlier snapshots untouched; no active jobs or output reviews. Original test unopened.

[Candidate record](records/plan-sft-candidate.json), [decision](records/plan-sft-decision.json),
[review](records/plan-sft-review.json), [samples](PLAN_SFT_SAMPLES.md),
[training targets](PLAN_SFT_TARGETS.md). Existing runtime defaults unchanged.
Next: confirm frozen candidate on fresh changed-wording supply/tool and prose cases
before integration; do not reuse reserved answers as new training without replacing
that evaluation. No automatic training or sweep queued.

Adapter: `runs/smollm2-lora-seed42-pilot-20260927T181305Z-87af02/adapter` (legacy runner directory prefix; plan-SFT record/data identify this experiment).
