# SmolLM2 reference: quality, local fit and architecture

September 25, 2026. User authorized finding and evaluating a larger Hugging Face
model with credible quality evidence that runs comfortably, then comparing architecture.
User predicts: most stories become consistent. No local training is authorized by this phase.

## Selection before generation

Select `HuggingFaceTB/SmolLM2-1.7B-Instruct`, pinned revision
`31b70e2e869a7173562077fd711b654946d38674`. It is a substantial increase from52M.
[Publisher model card](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct)
reports IFEval56.7 and MT-Bench6.13, with reproducible evaluation tooling. These
are publisher-reported benchmarks, not proof of our story-task performance or
independent review consensus. The [research paper](https://arxiv.org/html/2502.02737v1)
documents data ablations and training. This offers auditable evidence beyond likes.

Also considered Qwen3-1.7B and Qwen3.5-0.8B. Qwen3 has thinking/chat-mode choices;
Qwen3.5 adds a newer multimodal/hybrid runtime. SmolLM2's established text-only Llama
implementation runs in the already-tested Transformers version. This is a choice
for a bounded, reproducible local comparison, not a claim it is best or newest.
Only selected weights downloaded. About3.42GB stored weights; verify actual footprint.

## Frozen evaluation

Same24 story beginnings (16 newer,8 older), native bundled tokenizer/chat template.
System message: `Continue the story in simple English. Return only the continuation, without repeating the beginning.`
User message: unchanged story beginning. Greedy96 new native tokens, native EOS,
no sampling, repetition penalty, reasoning trace or examples. FP16 MPS, batch1,
torch2.6.0, transformers4.49.0, accelerate1.4.0, four CPU threads. No remote code.
This tests normal instruct-model use; chat wrapper, training, precision and tokenizer
differ from earlier raw-prefix FP32 references. No size-only or architecture-only claim.

An8-token smoke on an unrelated prompt checks memory before the24 tests. No scoring
or tuning from smoke. Operational comfort: sampled driver allocation <=6GiB,
process peak RSS<=8GiB, median warmed generation>=10 tokens/sec. Report system swap
before/after, noting system-wide confounding; >256MiB growth prevents an unqualified
comfortable verdict. Short-context inference only, not full training/long-context fitness.
Fail/stop if driver exceeds6GiB or run exceeds15 minutes; no quiet precision change.

Freeze same grammar/coherence/premise0–2 rubric, all24 full outputs plus16 newer
60-word excerpts. Single unblinded reviewer; historical scores unchanged. Fantasy
and cutoff alone are not errors. Absolute newer gate: grammar>=1.75, coherence>=1.25,
premise>=1.25, >=12/16 with coherence AND premise2, repeated4-gram fraction<=.05.
Clear newer improvement over52M requires >=9/16 full C+P, no worse rubric means,
and repetition<=52M+.02. Older results reported separately. Neither rule is a
significance test or universal reliability claim.

Pin/check file sizes, LFS weight SHA-256 and local hashes. Save model/config/versions,
rendered prompts, token IDs, all outputs, source/protocol snapshots, timings and memory.
Check unique-parameter hashes before/after. Reproduce all24 outputs with a separately
orchestrated cached argmax loop. Also audit all generated next-token decisions in
one teacher-forced no-cache forward per story; record any numerical argmax differences
without changing primary outputs. Compare architecture from loaded modules/config.
Keep original final specialist test unopened; no training or additional model sweep.

## Completed result

Run `smollm2-reference-20260926T001417Z-0116e7` completed in118.76 seconds including loading/audits.
Actual unique parameters **1,711,376,384**. User predicted most stories become
consistent: supported on this small prompt set (11/16 newer,16/24 overall), not
proof of general reliability. No local weights changed.

| Full coherence AND premise | Published19.70M | Published51.99M | SmolLM2-1.711B |
| --- | --- | --- | --- |
| Newer16 prompts | 3/16 | 6/16 | 11/16 |
| Older8 prompts | 5/8 | 4/8 | 5/8 |
| All24 | 8/24 | 10/24 | 16/24 |

Newer mean grammar2, coherence1.6875, premise1.875. Repeated word four-grams0%.
**Clear improvement passes; absolute reliability gate fails only the12/16 full
coherence+premise count.** Thresholds unchanged. Older coherence1.625/premise1.5.
The60-word excerpt review has the same11/16 score. This is a single unblinded
reviewer; historical ratings remain unchanged, so scores are descriptive, not a
statistical or independent blinded trial.

Improved prerequisite handling: Grace puts down the soup before moving the chair;
the dog digs up its toy before showing it; Ella takes the sandwich from her bag
and feeds the puppy; sisters suggest tape instead of missing glue. Problems remain:
the mitten becomes a glove; injured bird flies across before learning how; rainbow
search becomes bird rescue. Three newer outputs only restate the setup (seeds,
kitten, paper boats). The bear eats cake without developing the promise conflict.
Breaking a promise is not itself an impossible event; the weak score concerns the
undeveloped central conflict, not a requirement that characters always behave well.

Output brevity matters: newer completions average27.69 regex words versus67.69 for
the52M reference.23/24 stopped at native EOS;882 generated tokens total. These scores
measure short continuation consistency, not sustained full-story writing. Zero
within-output repeated four-grams does not detect copying the supplied prompt.
The chat instruction explicitly requested only a continuation; that instruction
and post-training differ from raw-prefix references and are material confounds.

## Comfortable local inference: measured, limited scope

Apple M2 Pro,16GiB unified memory. Native16-bit FP16 MPS, no quantization, batch1,
short rendered prompts. Median warmed generation **17.00 native tokens/sec**.
Sampled driver maximum **4.893GiB** (5,253,578,752 bytes). Process peak RSS
**3.539GiB** (3,800,367,104 bytes). These overlap in unified memory; do not add them.
System swap used2402.31MiB before and after the measured run. All four fixed comfort
checks pass; system swap is machine-wide, not model-only. This establishes comfortable
short-context inference in this session, not full fine-tuning or maximum-context fit.
After release, model tensor allocation0; driver65,994,752 bytes. No Metal error.

## Architecture comparison

| Feature | TinyStories reference | SmolLM2 reference |
| --- | --- | --- |
| Total unique parameters | 51.99M | 1,711.38M |
| Family | GPT-Neo dense decoder | Llama-style dense decoder |
| Blocks | 8 | 24 |
| Hidden width | 512 | 2,048 |
| Query / KV heads | 16 /16 | 32 /32 |
| Attention head width | 32 | 64 |
| Attention span | Alternating global/local256 | Full causal attention |
| Position representation | Learned absolute embeddings | RoPE, theta130,000 |
| Normalization | LayerNorm | RMSNorm |
| Feed-forward | 512→2,048→512, GELU | Gated2,048→8,192→2,048, SwiGLU |
| Vocabulary | 50,257 | 49,152 |
| Input/output embeddings | Shared | Shared |
| Configured context, not stress-tested | 2,048 | 8,192 |
| Native interface used | Raw story prefix | Chat instruction + story prefix |

SmolLM2 contains100,663,296 token-embedding parameters (about5.9%); its24 blocks
contain1,610,711,040, plus2,048 final-norm parameters. The52M model allocates about
49.5% to token embeddings. Both are dense Transformers, not mixtures of experts.
The architecture was checked against pinned config and installed Llama module code.
Gated feed-forward processing, deeper/wider layers and RoPE are concrete differences,
not demonstrated causes of the gains. More heads do not mean separate expert models.

The publisher reports approximately11 trillion pretraining tokens plus supervised
instruction tuning and preference optimization; our larger custom prose runs used
33.6 million tokens each, with different tokenizers. SmolLM2 includes general web,
code and math data, not exclusively prose. See the [model card](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct)
and [training paper](https://arxiv.org/html/2502.02737v1). This immense training and
post-training difference prevents attributing the result simply to architecture.
It also argues against expecting a copied architecture to reproduce these weights'
capabilities under our small training budget.

## Verification and artifacts

Ten downloaded files verified against pinned sizes/local hashes; safetensors weights
match LFS SHA-256. No remote code executed. Loaded keys/shape checks passed, measured
parameter counts saved. All24 outputs reproduce exactly through a separately
orchestrated cached argmax loop. Unique-parameter before/after fingerprints match.
The no-cache teacher-forced audit differs at3/882 next-token decisions (story indices
3,6,20; token positions6,61,12). Primary outputs were not changed. This documents
numerical path sensitivity; it is NOT exact no-cache inference reproduction, and
the cause was not isolated. No local training or wider precision investigation.

Initial run `smollm2-reference-20260926T001331Z-224e4c` exited before smoke/generation
because loading metadata contained a Python set, which JSON could not serialize.
Normalization fixed it in a new run. Its original run.json retains stale `running`
status because its error handler hit the same serialization issue; the
[external failure record](records/smollm2-reference-failed-attempt.json) records the
actual stopped failure and traceback without altering the original source snapshot.
No such process remains. Project dependency declarations/lock and old model records
remain unchanged; `uv --with` supplied temporary pinned runtime dependencies.

[All24 outputs and16 excerpts](SMOLLM2_REFERENCE_SAMPLES.md),
[result](records/smollm2-reference-result.json), [review](records/smollm2-reference-review.json),
[decision and memory checks](records/smollm2-reference-decision.json).

## Next step

Use this checkpoint as a stronger local reference, while keeping the52M and custom
models for learning experiments. Next proposed task is a frozen set of new multi-event
stories and paired counterfactuals (swap who owns/gives/drops each object), testing
answer changes and continuation consistency without tuning on this24-prompt set.
This addresses whether the apparent tracking gain survives new cases before any
fine-tuning. No further model download, training or evaluation sweep is queued.
No default model replacement, commits or pushes. Data/weights are ignored and local.
