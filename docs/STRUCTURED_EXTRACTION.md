# Structured event extraction

Protocol fixed September 25, 2026 before training/scoring. Hypothesis: replacing
vocabulary generation with learned action classification and pointers to observed
argument mentions reduces invented entities and improves unseen-language transfer.
This is a representation/head/loss intervention, not merely extra training.

Use exactly extraction-language-v1's 672 training stories/5,712 event occurrences,
wording, tokenizer and event order. Two fresh seeds 42/43, 2,000 updates or 180
training seconds, batch16, AdamW .001, weight decay0, clip1, FP32, one run at a time.
One disposable 20-update smoke first; no adaptive trials or extensions. Supervisor
cap adds 600 seconds for evaluation. Same two-layer width128 causal GPT backbone;
replace 8,192-way vocabulary output with 3-way action classifier and two learned
bilinear mention pointers. Head parameters differ; report actual parameter count.
Mean of three cross-entropy losses per event. Same occurrences/update budget, NOT
same supervised-token count, FLOPs, training time, or identical initialization.

Keep baseline schema/event prompt. Recognize exact, case-sensitive schema names
and rooms in the visible sentence, retaining their occurrence order. Pointer
candidates are their contextual last-BPE-token representations; final prompt token
queries both heads. Mention finding is hand-written scaffolding, not learned NER.
No action/type-based masks, argument sorting by gold roles, gold state, simulator
outputs, or gold event labels in inference. Each pointer can select any observed
mention, including the same mention as the other pointer. Mask padding only.
Unsupported triples fail existing schema validation with no repair.

Compare saved broader generative extractors:
42 extraction-language-20260925T142131Z-df5292;
43 extraction-language-20260925T142345Z-dc9570.
Verify parent/source/data/output hashes before reuse. Compare all 480 existing
observed development stories, labeling the older 240 separately. These inspected
sets are development diagnostics, not a fresh blind test. Original final test
stays unopened. Primary improvement gate: >=5 percentage points in pooled
syntax/lexical/both_new answer accuracy in EACH seed, with no regression in any of
those three category answer accuracies. Reliability gate: >=95% answers and >=90%
both-correct pairs in each of five newer groups, both seeds; training >=95% too.
Report action, subject, target, both arguments and exact triple accuracy separately,
invalid stories and whole-state correctness, category regressions and all scores.

Frozen 562-parameter tracker stays identical; own-predicted-state rollouts only.
Check all development triples/answers after checkpoint reload, training weights
changed, checkpoint optimizer steps, and independent replay of saved events.
Save source/data/config/tokenizer/weights/hashes and MPS phase memory samples.
Same narrow action-type signatures can permit shortcuts: success does not prove
verb meaning, broad understanding, or that overfitting in general is solved.
20M model/corpus, direct models, old snapshots and final test are unchanged.

User prediction: "Both action recognition and argument selection become reliable."

## Completed results

Both seeds completed 2,000 updates, each consuming exactly the same 32,000 event
occurrences as its saved generative baseline. Each used 96,000 categorical labels
(three per event); these are not comparable to baseline generated target tokens.
2,523,591 parameters versus 3,539,012 baseline. Training took 72.62/73.56 seconds.
All 672 training stories/pairs and all 5,712 training event triples correct in both.

Final story answers, baseline → structured (48 stories per category):

| Group | Seed 42 | Seed 43 |
|---|---:|---:|
| Familiar forms | 100% → 100% | 100% → 100% |
| New sentence structures | 52.1% → 68.8% | 89.6% → 83.3% |
| New verbs/location words | 20.8% → 100% | 27.1% → 100% |
| Both new | 31.3% → 75.0% | 29.2% → 83.3% |
| Longer familiar stories | 100% → 100% | 100% → 100% |
| All 240 | 60.8% → 88.8% | 69.2% → 93.3% |
| Three unfamiliar groups (144) | 34.7% → 81.3% | 48.6% → 88.9% |

Unfamiliar-group pairs improve 2/72→58/72 and 19/72→64/72. Both seeds exceed
five-point pooled improvement, but the full improvement gate FAILS because seed43
regresses three answers on syntax. Reliability FAILS in both seeds. Keep both
models as experimental candidates; do not claim a universally better replacement.

Old diagnostic regressions also matter: seed42 old_wording 23/48→11/48 and old_both
23/48→9/48. Seed43 improves those 27/48→36/48 and 29/48→34/48. Old familiar/order/long
stay 48/48 for both. All old/new scores remain separate in the record.

Field diagnostics on newer syntax and both_new groups (480 event occurrences each):
seed42 action/exact triples 462/480 (96.25%), both arguments 472/480 (98.33%);
seed43 action/exact triples and both arguments 472/480 (98.33%). Both seeds 100%
all fields on familiar, lexical and long groups. These are event occurrences,
including repeated local sentences, not independent novel-language samples.
Even 98% event accuracy can fail many multi-event stories. In the five newer
groups every failed story has an invalid predicted triple; every successful story
also has every state correct. No repair/oracle substitution is used.

Examples from actual saved outputs:
- Seed42: “The room that Sam goes to is the hall.” → `place Sam hall`.
- Seed43: “The person taking the book is Maya.” → `place book Maya`.
- Seed43 old diagnostic: “In the garden lies the key.” → `pick_up garden key`.

The user predicted both action and argument recognition become reliable. The
large gains support the structural approach, but remaining failures and seed /
category regressions do not establish that prediction across held-out wording.
Perfect new-verb results can exploit this world's unique entity-type signatures;
they do not demonstrate general verb understanding.

Runs:
- Smoke: `structured-extraction-20260925T144216Z-cf0f15`.
- Seed42: `structured-extraction-20260925T144330Z-9c663d`.
- Seed43: `structured-extraction-20260925T144513Z-824b5b`.

119 tests pass. Both workers regenerate all 480 development triples/answers and
histories identically after checkpoint reload. Reporter checks snapshot/parent
hashes, dataset regeneration, exact baseline event-batch exposure, full Adam step
counts, field/story scores and complete frozen-tracker replay for train/dev and
baseline dev. Max sampled MPS driver 227,000,320 bytes (~0.227 GB); end live tensors
zero. Phase samples are not continuous peaks. Final test, old weights and 20M
track remain unchanged. No active training. Everything local/uncommitted.

[Verified results](records/structured-extraction-result.json).

The frozen diagnostic is now completed: see [findings](ENTITY_SWAP_DIAGNOSTIC.md). The next proposed training experiment is in [RESUME.md](RESUME.md).
