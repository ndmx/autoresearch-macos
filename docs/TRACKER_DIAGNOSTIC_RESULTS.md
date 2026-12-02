# Why the tracker interpreter failed: mode diagnostic

September28,2026. [Protocol](TRACKER_DIAGNOSTIC_PROTOCOL.md),
[run record](records/tracker-model-diagnostic-v1.json),
[metrics](records/tracker-model-diagnostic-v1-results.json).

**Thinking disabled was a major contributor on the tested choices.** The same
original quantized model, exact messages, candidate ordering and scoring produced:

| Mode | Correct choices | Valid integer JSON | Median tokens | Median latency |
| --- | ---: | ---: | ---: | ---: |
| Nonthinking, greedy | 1/8 | 5/8 | 7 | 0.407s |
| Nonthinking, sampled | 1/8 | 5/8 | 7 | 0.405s |
| Thinking, same sampling | 8/8 | 8/8 | 594.5 | 5.329s |

Both sampled arms used temperature0.6,top-p0.95,top-k20,seed42. All arms had a
2048token cap; none hit it. Greedy outputs exactly reproduced all8 prior outputs,
so merely increasing the original32token ceiling did not change those failures.
Changing the sampler alone did not improve accuracy. Enabling native thinking
under matched sampling did. No weights,tool code,prompt wording,or reference
answers were changed between the compared conditions.

This identifies an actionable inference-mode effect,not a complete mechanistic
explanation or proof that thinking is always necessary. Only first-event choices
from the first8 previous guided stories were replayed:all are movement sentences.
These are diagnosis cases already seen during development,not a fresh benchmark,
not full-story tracking,and not tests of pickup/drop interpretation. Single seed
and one output per condition do not quantify variability. The increased latency
and generated tokens are real costs.

## What was checked

- All converted model files matched the saved conversion hashes. Source tokenizer
  files also matched the original download manifest.
- All16 rendered prompt variants (8cases×2modes) produced identical token IDs with
  the converted tokenizer and original source tokenizer. Rendering then encoding
  reproduced `apply_chat_template` IDs exactly.
- Native template intentionally inserts an empty completed thinking block when
  `enable_thinking=False`. Earlier tool runners explicitly set that flag.
- Pinned MLX-LM runtime accepts token-ID prompts directly; the wrapper forwards
  template arguments to the Hugging Face tokenizer. The detokenizer property
  creates a new instance for each generation,so no shared detokenizer state was
  found. No reused prompt cache is passed by these runners.
- Final-answer scoring separates the generated native thinking block at its
  closing delimiter. Unfinished thinking does not count as a final answer.
- The bundled [Qwen model card](../data/qwen3-reasoning-v1/README.md) recommends
  sampled decoding for thinking and nonthinking. Its thinking defaults are used
  here. Nonthinking card defaults0.7/top-p0.8 differ from the matched sampler;
  this diagnostic prioritizes isolating mode under the same sampler.

These checks found no tokenizer mismatch or obvious input/streaming corruption.
They do not prove quantization is lossless or rule out every runtime defect.
The same quantized checkpoint succeeds with thinking,so corrupted weights are
not needed to explain these particular failures.

## Correction to the project interpretation

Earlier tool results remain accurate descriptions of their **nonthinking JSON
workflows**,but are not evidence that this model cannot interpret simple events.
The previous focus on tool descriptions/procedural prompting missed an essential
mode control. That check should have happened before repeated interface trials.
Calculator gains remain valid for their measured nonthinking baseline; do not
compare them against the model's native thinking ability without a matched run.

Next: evaluate the complete guided workflow with native thinking,an adequate
per-event budget,and explicit extraction of final JSON after `</think>`,on fresh
stories spanning move/place/pickup/drop. Keep event fidelity separate from final
location accuracy. Do not simply turn on thinking while retaining the32token cap.
No follow-up evaluation or training was launched in this diagnostic.

Run `tracker-diagnostic-20260928T180812Z`,24 responses,46.82s. Peak MLX active
1.598GiB,RSS1.320GiB,zero new swap. Two focused scoring tests pass. Completed run,
source,case and protocol hashes verified. Prior snapshots and reserved tests
untouched; no pending GPU jobs or weight changes. Local and uncommitted.

## Subsequent full-story validation

[Fresh full-story pilot](NATIVE_TRACKER_RESULTS.md) is now complete:thinking10/20
fully correct versus0/20nonthinking. Improvement transferred,but8timeouts and
2other failed stories prevent a reliability claim. No weights changed.
