# A small model using SmolLM2's architecture family

User asked whether our small model can mimic the downloaded model's architecture.
Clarification offered: architecture, teacher-generated examples, or both. Until an
answer, implement the common prerequisite only: a separate architecture prototype
and bounded training smoke. Do not infer permission for a large distillation run.

Pinned local SmolLM2-1.7B-Instruct config:24 Llama decoder layers,width2048,32
attention and KV heads,MLP8192,RoPE130000,RMSNorm1e-5,SiLU gated MLP,tied embeddings,
49152 vocabulary,8192 context. No grouped-query reduction in this specific checkpoint.
Official source: https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct .
Model card reports11T pretraining tokens; copying architecture does not copy weights,
knowledge, corpus size or resulting quality. Token exposure includes reuse; it is
not unique corpus size. No11T-token download/training proposed on this machine.

Prototype: seven Llama decoder layers,width384,6 attention/KV heads,head64,MLP1536,
same norm/rotary/gating/tied-embedding choices. Existing8192-token local tokenizer,
512 context for compatibility with our prose experiments.19,666,560 parameters
versus our19,661,000-parameter custom GPT. Architectures have different depths,
heads,embedding allocation and blocks; any comparison tests the full architecture
package, not one component. Existing trained weights cannot transfer directly
across shapes/implementations. Fresh initialization; old models preserved.

A16-update feasibility smoke uses existing checked TinyStories corpus,4×256 tokens
per update (16,384 total),FP32,AdamW3e-4,weight decay.01,gradient clipping1.0,seed42.
Fixed4,096 held-out development tokens scored before/after, no threshold tuned on
outputs. Check finite gradients,changed weights,tied weights,hashes and saved-model
reload. Caps5min,4GiB driver,6GiB RSS,512MiB swap growth; run only after other GPU
jobs release memory. This tests trainability, not superiority, prose coherence or
convergence. Different optimizer/exposure from earlier prose runs prevents a direct
performance comparison. No generated teacher data in this smoke.

If teaching from SmolLM2 is desired, collect checked training-only outputs. For
tracking, simulator labels remain authoritative because SmolLM2 makes mistakes.
Distillation can use filtered teacher responses without matching tokenizer; full
logit matching requires aligned vocabularies or a specified alignment method.
Next substantive experiment would separately compare architecture on matched prose
data/compute, then teacher-data effects with fixed architecture. Do not change both
and claim to have identified which caused an improvement.

## Architecture comparison

| Feature | Existing prose GPT | Small SmolLM2-style prototype | Downloaded SmolLM2 |
| --- | --- | --- | --- |
| Parameters | 19,661,000 | 19,666,560 | 1,711,376,384 |
| Decoder layers | 4 | 7 | 24 |
| Width | 384 | 384 | 2048 |
| Attention / KV heads | 3 / 3 | 6 / 6 | 32 / 32 |
| Vocabulary | 8192 | 8192 | 49152 |
| Feed-forward | squared ReLU | SwiGLU | SwiGLU |
| RMS normalization | no learned scale | learned scale | learned scale |
| Input/output embeddings | separate | shared | shared |
| Extra value embeddings | yes | no | no |
| Initialization here | previously trained | random | pretrained |

The custom model also has residual mixing scalars and its existing window schedule.
The prototype preserves our tokenizer and corpus, rather than adopting the teacher's
49152 vocabulary, which alone would allocate18.9M embedding parameters at width384.

## Completed feasibility result

Run `smollm2-style-smoke-20260926T084950Z` completed16 updates/16,384 training tokens in
4.18 measured model-work seconds (excludes input verification/setup).
All19,666,560 parameters trainable inFP32. Fixed held-out4096-token NLL decreased
9.0823→6.8703; this is an early learning signal,
not a useful prose-quality result or a controlled comparison against the old model.
Weights changed, gradients finite, tied embeddings checked, saved checkpoint reloaded
with matching fingerprint. Maximum sampled driver1.197GiB; no swap growth. Source,
configuration, corpus hashes, input-stream hash and serialized model hash recorded.

[Smoke evidence](records/smollm2-style-smoke.json),
[configuration](../experiments/smollm2-style-20m.json),
[runner](../scripts/smoke_smollm2_style.py). Saved weights under the run's `model/`
are local/ignored. No existing checkpoint modified; no teacher-generated data used.
The architecture-vs-distillation clarification was unanswered during this run;
only the common architecture feasibility step was executed.

Next proposed experiment: freshly initialize both~20M architectures, match tokenizer,
prose data stream,token exposure,context,precision and optimizer recipe, and compare
held-out loss plus reviewed story consistency across two seeds. This is a whole-
architecture comparison. Teacher-data training is a separate later factor, not
implicitly included. No full corpus training or large download queued.
