# Published TinyStories reference evaluation

September 25, 2026. User authorized evaluation of the previously proposed
`roneneldan/TinyStories-8M` reference. No training or custom-model changes.

## Protocol fixed before generation

Pin revision `8612e3b15c66ffa94eaa6ee0de5c96edd2d630af`; download only config,
weights, tokenizer files and source readme. Verify file sizes and LFS SHA-256,
record all local SHA-256 values. Load standard GPT-Neo implementation, no remote
code, native bundled tokenizer. Count unique loaded parameters, token/position
embeddings and transformer remainder; the model name is not a measured size.

Use the identical 16 fresh and 8 old prompts from the prose size comparison.
CPU FP32, torch 2.6.0, transformers 4.49.0, four CPU threads. Greedy generation,
96 new native tokens, native EOS, no added BOS (native tokenizer's normal encoding),
no chat template, repetition penalty, sampling, beam search or retry selection.
Record generated token IDs, EOS status, word counts and time. No raw token-loss
comparison across tokenizers. One published checkpoint, not two new training seeds.

Rate all 24 full outputs on the same grammar/coherence/premise 0–2 rubric. Grammar:
2 mostly grammatical, 1 mixed errors, 0 pervasive breakdown. Coherence: 2 consistent
progression, 1 weak/repetitive progression or minor ambiguity, 0 major contradiction
or role/state collapse. Premise: 2 preserves the central setup/goal, 1 partial,
0 abandons or contradicts it. Fantasy and cutoff alone are not errors. Compute
fresh/old separately; compare with previously saved local-model ratings. This is
an unblinded single-reviewer reference assessment, not an independent blind trial.

Reuse absolute fresh quality gate: grammar >=1.75, coherence >=1.25, premise >=1.25,
at least 12/16 with coherence AND premise 2, repeated word four-gram fraction <=.05.
One-checkpoint pass is not the original two-seed reliability claim. Native token
lengths differ: additionally rate the first 60 whitespace words of every fresh
reference output, retaining shorter outputs unchanged. This sensitivity view has
no separate adoption gate; it tests whether apparent gains require longer outputs.
Do not rerate old local outputs or select easier prompts after seeing results.

Verify weights unchanged by before/after tensor hashes. Independently reproduce all
24 greedy token sequences with an explicit no-cache forward/argmax loop. Save
source, protocol, inputs, package versions, model metadata and all outputs.
Keep runtime bounded to 10 minutes of generation/replay; preserve failure evidence.
No final specialist test access or automatic follow-up training/download sweep.

The publisher's training-token budget and overlap with these development prompts
are not established. Architecture, training recipe, tokenizer and exposure differ;
this reference can demonstrate a capability gap, not isolate its cause.

## Results

Completed `tinystories-reference-20260925T235112Z-973717`. Generation plus independent replay took 22.66
CPU seconds. No weights changed. No prediction received before generation.

**The reference is better on this small development sample, but still fails our
fixed story-quality gate.** Its fresh scores are grammar 2.0000, coherence .8125,
premise 1.1250, with only 3/16 fully coherent AND premise-preserving outputs.
The threshold was 12/16, plus mean coherence/premise >=1.25. Grammar and repetition
pass; coherence, premise and full-story count fail. Older prompts score 5/8 on the
joint rubric, with coherence/premise 1.5 each. Do not hide that fresh/old difference.

| Model | Fresh coherence /2 | Fresh premise /2 | Full C+P | Repeated 4-grams |
| --- | --- | --- | --- | --- |
| Our 8.06M, seed 42 | .2500 | .5000 | 0/16 | 8.19% |
| Our 8.06M, seed 43 | .3750 | .5625 | 1/16 | 4.74% |
| Our 19.66M, seed 42 | .3750 | .5000 | 0/16 | 10.36% |
| Our 19.66M, seed 43 | .6875 | .8750 | 1/16 | 8.34% |
| Published reference, 19.70M total | .8125 | 1.1250 | 3/16 | 4.17% |

Reference fresh completions average 70.75 regex words, versus about 60–63 for our
models. The predeclared 60-whitespace-word excerpts average 59.875 regex words;
all 16 receive the same rubric scores as their full outputs. This is a length
sensitivity check, not an exactly matched token or word budget experiment.

Successes include repairing the sunk boat before sailing it, finding Mia's ball
before playing, and moving Lucy's reading indoors. Failures include the duck's
already-found mitten becoming its own missing mitten, Noah becoming an older
sister, and the hungry puppy's food need disappearing into friendship prose.
All outputs and rating explanations are [published here](TINYSTORIES_REFERENCE_SAMPLES.md).

## Actual model size and architecture

The checkpoint named `TinyStories-8M` contains **19,702,528 unique loaded parameters**:
12,865,792 token-embedding parameters, 524,288 positional embeddings, and 6,312,448
remaining parameters. Input embeddings and output head share one weight tensor;
count it once. The name is not a measured total parameter count. Our larger model
has 19,661,000 parameters, so this reference is approximately the same total size.

Its [pinned publisher configuration](https://huggingface.co/roneneldan/TinyStories-8M/blob/8612e3b15c66ffa94eaa6ee0de5c96edd2d630af/config.json)
has eight GPT-Neo blocks, width 256, 16 attention heads, alternating global/local
attention, a 256-token local window, and a 50,257-token vocabulary. Our 19.66M
model has four blocks, width 384, three heads and an 8,192-token vocabulary.
The observed gap cannot establish which architecture, optimizer, training volume,
corpus or tokenizer difference caused it. No raw cross-tokenizer NLL comparison.

## Verification and limitations

All eight downloaded files match recorded sizes; the weight LFS hash matches the
pinned Hub metadata, and all files have local SHA-256 records. All 24 cached
`generate` token sequences exactly match an explicit no-cache forward/argmax loop.
Unique-parameter fingerprints before and after inference match. All 16 legacy
causal-mask/masked-bias buffers match the current library's generated buffers.
Final report verifies source/protocol/input/output hashes and retained historical
ratings; no custom checkpoint or model defaults were changed.

First attempt `tinystories-reference-20260925T235048Z-3a7e4b` failed before generation:
the published checkpoint stores the tied embedding/output matrix only once, while
strict loading expected both names. The corrected loader verifies tying and supplies
the alias, then loads strictly. Failed evidence and both immutable source snapshots
remain intact. Temporary `uv --with transformers==4.49.0` dependencies leave the
project lockfile and dependency declaration unchanged. No broad test-suite rerun
was needed for this separate inference script; actual full inference/replay and
buffer/provenance checks passed.

Only one published checkpoint and one unblinded reviewer were assessed. Historical
scores came from the previous label-hidden review, not simultaneous re-rating.
Sixteen new-to-us development prompts are not an untouched final benchmark or
proof of absence from the publisher's data. The publisher's training-token budget
and complete training provenance remain unknown. This is evidence of a limited
behavioral advantage, not statistical proof or a reliable general model.

[Result](records/tinystories-reference-result.json),
[review](records/tinystories-reference-review.json),
[decision](records/tinystories-reference-decision.json),
[buffer audit](records/tinystories-reference-buffer-audit.json).

Next proposed task: design one bounded supervised fine-tuning pilot from this
stronger reference, teaching explicit actor/object/goal preservation with checked
short continuations, held-out combinations and sentence orders, plus broad-story
retention. Prior custom-model curriculum did not pass retention, so this is a new
hypothesis, not an assumed solution; freeze controls and gates before any run.
No such training or additional model download is queued. All changes local and
uncommitted; downloaded weights remain ignored and need separate backup.
