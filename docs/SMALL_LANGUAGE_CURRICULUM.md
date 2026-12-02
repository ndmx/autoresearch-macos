# Small-language candidate corpus

September 25, 2026. Prepared for the separate 19,661,000-parameter language model;
the [matched20M pilot](LANGUAGE_COMPARISON.md) has now trained on this pack.
The immutable pack manifest and original verification retain their creation-time status. User authorizes downloading and mixing
suitable corpora. Existing mixed-v2 and all weights remain intact.

## Contents and checks

`data/small-language-curriculum-v1` contains 2,845 training records and 467 validation
records, using the existing 8,192-token tokenizer. No new tokenizer was trained.

| Source | Train records | Validation records | Train tokens |
|---|---:|---:|---:|
| TinyStories GPT-4 story slice | 1,071 | 129 | 247,929 |
| Generated addition/subtraction | 1,102 | 98 | 15,428 |
| Simulator-checked tracking QA | 672 | 240 | 59,140 |

Source: [roneneldan/TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories),
revision `f54c09fd23315a6f9c86f9dc80f725de7d8f9c64`, source-train file
`TinyStoriesV2-GPT4-train.txt`; card declares CDLA-Sharing-1.0. Source card, URL,
revision, response headers and hashes are preserved. Download is capped at 4 MiB
of the file body, closes its connection and exits normally. It is a convenience
prefix, not a representative random sample. It does not use the publisher's
validation split. Local validation is held out from this source-train slice.

Selected first 1,200 accepted complete stories (60–350 whitespace words), rejecting
56 length/ending failures before reaching the cap. Exact normalized duplicates and
5-word-shingle Jaccard similarity >=.8 are filtered globally before hash splitting.
No duplicate removals occurred in this selected prefix. This is lexical near-
deduplication, not a guarantee of semantic independence. Story checks do NOT
certify factuality, narrative quality, bias, or suitability for arbitrary tasks.

Arithmetic enumerates operands a=1..30, b=1..20, addition/subtraction; inverse
arithmetic checks every target. Both operations for an operand pair stay together
in the split. Tracking reuses the new curated specialist train/development
boundaries, retaining each counterfactual pair together. Simulator labels are
replayed; the original specialist final test is excluded.

JSONL records retain source/category/provenance. Token arrays and document offsets
load with `document_data.load_pools`. Proposed sampling is **60% stories, 20%
arithmetic, 20% tracking by tokens**, not documents. The existing deficit scheduler
was checked on 1,000 emitted records and the packing boundary was checked. Stored
training tokens total 322,497, so longer training repeats this small pilot; this
is not a substitute for a large, diverse pretraining corpus.

No code examples, broad factual explanations or conversation data are mixed in
this first version. The earlier SmolTalk pilot remains separate. Add domains only
with task-specific validation, rather than treating all synthetic output as truth.

## Evaluation design before future training

A future old-corpus versus curated-corpus comparison should use identical model,
tokenizer, optimization and training-token budget, plus these SAME validation
streams for both arms. Score each stream separately and use one fixed aggregate
weighting. Never compare each model's loss on its own different corpus as a win.

Evaluate arithmetic answer accuracy on held-out operand groups; tracking exact
answers and both-correct pairs by category; story loss and a fixed, explicitly
reviewed generation rubric. This small corpus does not yet supply a validated
broad-assistant benchmark. A lower language loss cannot establish reasoning or
instruction-following ability. Choose and record the bounded 20M training budget
and baseline protocol before running it; this corpus preparation did not select
a winning mixture using validation scores.

## Reproduce and inspect

- Builder: `scripts/build_small_language_curriculum.py` (network download once,
  refuses to overwrite a completed pack).
- If a first build was interrupted after saving the source, `--from-saved` avoids
  another download; it still refuses to overwrite a completed manifest.
- Read-only verifier: `uv run --frozen python scripts/verify_small_language_curriculum.py`.
- [Manifest](records/small-language-curriculum-manifest.json).
- [Verification](records/small-language-curriculum-verification.json).

Ignored source data and token arrays are local, not Git-backed. Public source
license/provenance is preserved; no redistribution or publication was performed.

### Editorial spot check

A six-story systematic validation spot check found clear article/wording defects
in one story (source index 207). This is not a representative defect-rate estimate,
but it confirms format filtering is insufficient to call the whole pack polished.
The immutable candidate and validation records were retained unchanged. Before
20M training, define a quality policy on a separate source-training review sample
and apply it consistently, rather than selectively fixing inspected validation
examples. [Spot-check record](records/small-language-editorial-spotcheck.json).

### Arithmetic evaluation audit

The initial split groups ordered operand pairs. A further audit found that 60 of
98 validation exercises have the reversed operand pair in training (including
30/49 additions). They cannot establish transfer to unseen unordered operand
pairs. Before any 20M evaluation, the primary arithmetic task subset is therefore
fixed to the remaining **38 exercises**; report the 60 exposed cases separately.
The immutable language-validation stream remains unchanged for common loss
comparisons. Numbers/operations are still familiar, so even this stricter subset
is not broad mathematical reasoning. [Fixed task IDs and audit](records/small-language-arithmetic-evaluation.json).
