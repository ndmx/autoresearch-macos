# Prompt-only versus trained tool use

September 29, 2026. **Tool-call selection improved, but this adapter is rejected
as a replacement.** The original accepted adapter and default CLI are unchanged.

[Protocol](TOOL_LEARNING_PROTOCOL.md), [usage](TOOL_LEARNING_USAGE.md),
[metrics](records/tool-learning-results.json), [audit](records/tool-learning-audit.json).

## What was actually built and run

A strict model-chosen loop exposes the exact calculator and validated historical
lookup. The host binds the journal; the model chooses tool/arguments or a final
answer/clarification. Real results return to the model. No hidden correction,
oracle fallback, arbitrary file selection, web access or weight update at inference.

Both arms use the same few-shot prompt, original four-bit Qwen3-1.7B, native
thinking and decoding settings. The second arm continues the accepted narrow
adapter with supervised trajectories. Its1,605,632LoRA parameters changed; the
base weights did not. No RL. Training:352examples,88updates,372seconds,LR1e-5.
Smoke used2updates from the parent; pilot restarted from the parent.

History fixtures are generated from gold simulator events, not model-read stories.
Training/evaluation use different names and numbers but related controlled
question templates. This is a small tool-interface pilot, not evidence of broad
natural-language or end-to-end story generalization. No original reserved final
or confirmation suite was opened.

## Paired results

| Check | Prompt-only | Tool-trained |
|---|---:|---:|
| Exact first tool and arguments (16 tool tasks) |2/16|15/16|
| Correct arithmetic answers |8/8|8/8|
| Correct history answers |1/8|6/8|
| Direct answers without unnecessary tools |8/8|8/8|
| Correct clarification without tool calls |5/8|1/8|
| All fresh final answers/clarifications |22/32|23/32|
| Earlier event extraction |64/64|63/64|
| Objective language preservation |6/6|5/6|

Five fresh errors fixed, four previously correct fresh cases regressed: only one
net gain. Baseline made just two requested calculator calls; six arithmetic
answers were internally calculated. Its one correct history answer was guessed
without consulting the journal. These are counted as correct answers, not tool-use
successes. The trained arm called tools on all16tool tasks;15calls matched exactly.
All16calls executed successfully, but correct execution does not imply correct
arguments or faithful final answers.

## Diagnosed failures

- **Result interpretation:** the trained model received explicit `status: unheld`
  for the key but answered with the name of an earlier holder from the evidence.
- **Time semantics:** asked where the key was AFTER step5, it queried BEFORE step5.
  The tool correctly answered the wrong question.
- **Missing information:** clarification fell5/8to1/8. It made five unnecessary
  history calls on ambiguous requests, then emitted unstructured refusals. Two
  other requests got plain prose instead of the required clarification JSON.
- **Preservation:** `17 + 26` became `17` with extra explanation. For an extraction
  sentence, `west room` became undeclared `room`; the existing guard rejected it.
- **Prose:** both brief probes retained their requested situations. The trained
  outputs were numbered, more repetitive and awkward. No clear new logical
  contradiction on these two samples; this does not establish broad preservation.

The frozen adoption gates fail overall accuracy, category minimums, net gain and
preservation. Passing the small prose check cannot override these failures.

## Resources and evidence

Training peak2.475GiBMLX/RSS1.430GiB; evaluations peaked1.929GiBMLX/RSS1.319GiB.
No new system swap. Everything stayed below the11GiBMLX/8GiBRSS/128MiBswap bounds.
87focused CPU tests passed. Read-only audit rescored both arms, compared identical
initial prompts, replayed all24tool calls, checked61data-file hashes,208cases,
232generations, saved source hashes, parent identity and adapter/base fingerprints.

Pilot: `runs/tool-learning-pilot-20260929T140815Z/adapter`.
Baseline: `runs/tool-learning-baseline-20260929T141441Z`.
Trained: `runs/tool-learning-trained-20260929T141643Z`.
Adapter SHA256: `7cc2071834a1a5ba408feebc3092f83aeb3aa63e894304a51a9be7e950acb25e`.
Training and evaluation snapshots are complete and unmodified. Local ignored
weights/data are not backed up by Git. No merge, commit, push or further run.

## Next decision

We have demonstrated that this small model can learn tool calling. The remaining
problem is reliable decisions and result use, not merely producing valid calls.
Keep this branch experimental. Before another training candidate, test a separate
interface design using the existing weights: structured missing-field selection
and compact result values, with exact value rendering by the host. Measure it on
fresh cases and identify host-enforced correctness separately from model learning.
Do not automatically recycle these evaluation failures into training or start
another training sweep. Ordinary-language regressions remain a reason to keep
any future tool adapter separate from the general/default adapter.
