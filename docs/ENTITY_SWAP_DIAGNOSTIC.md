# Frozen entity-swap diagnostic

Protocol fixed before scoring, September 25, 2026. No training or weight updates.
Use both structured-extractor checkpoints, seeds42/43. Evaluate the complete finite
grid, not a selection chosen after seeing outcomes: four familiar people, every
ordered pair (12 schemas), two familiar objects, three rooms; both active people
for move/pickup, each room for move/place. Pickup has no room argument. For each
of three actions use all12 trained wording templates and all2 templates from each
of syntax, lexical, both_new and old_wording. Total5,280 one-event prompts/model.
These are local event-extraction questions, not whole-story tracking evaluations.
No tracker rollout is needed; no new entities/actions, training or final-test access.

Report action/argument/exact-triple scores by family and template, plus template
behavior (all correct, all wrong, mixed). Within fixed template/context, measure
correctness changes under: active-person swap with identical schema; object swap
(in sentence where applicable and schema); room swap with identical room list;
and schema-person-list reversal with sentence and semantic labels unchanged.
Object swap on move is schema-only. Distinguish it when interpreting examples.
Schema-order control separates some prompt-layout effects. Full-grid template
accuracy mixes entity combinations and schema ordering; mixed behavior alone is
not proof of a particular causal mechanism. All entities are familiar. Local
prompts can overlap training: report exact overlap by family and never present
this as a blind generalization benchmark. Repeated related cases are not
independent evidence for confidence intervals.

Hypotheses: structure-only failure would be consistent across this entity grid;
correctness flips within one structure establish entity/context sensitivity.
Both can coexist. No success gate or training selection by a single aggregate.
Use exact predictions, no gold repair or action/type constraints. Save all outputs,
source/data/parent hashes and checkpoint-state equality before/after inference.
Reproduce each parent's saved480 development event outputs before the diagnostic;
fail on mismatch. One bounded evaluation process, both models sequentially, 300s
supervisor limit. Hash/replay verification after scoring. Original final test
remains unopened; existing data and weights remain intact. No adaptive additions.

User prediction pending; no answer assumed.

## Completed findings

Run `entity-swaps-20260925T145350Z-be4126`, both frozen checkpoints, zero updates.
No user prediction was received before scoring. All5,280 cases/model evaluated.
1,235 trained-family prompts exactly overlap training; all other families have
zero exact prompt overlap. This is an exhaustive diagnostic of the declared
finite grid, not a blind whole-story or unrestricted-language benchmark.

Exact local event triples:

| Wording family | Seed42 | Seed43 |
|---|---:|---:|
| Trained forms | 3168/3168 (100%) | 3168/3168 (100%) |
| New syntax | 488/528 (92.4%) | 516/528 (97.7%) |
| New vocabulary | 528/528 (100%) | 528/528 (100%) |
| Both new | 498/528 (94.3%) | 504/528 (95.5%) |
| Older wording | 466/528 (88.3%) | 504/528 (95.5%) |

Of60 action-specific templates, seed42 has55 entirely correct and5 mixed;
seed43 has56 entirely correct and4 mixed. No template is entirely wrong.
Failures concentrate in particular constructions AND depend on entity/context
choices. Thus a structure-only explanation is insufficient. These interventions
show sensitivity, not proof of the internal representation or literal memorization.

Examples holding the template and other inputs fixed:
- Seed43, schema people Maya/Leo, object key: “The person taking the key is Leo.”
  → `pick_up Leo key` (correct); substituting Maya → `place key Maya` (wrong).
- Seed42, schema people Maya/Sam, object key: “The room that Maya goes to is the
  kitchen.” → `move Maya kitchen`; substituting Sam → `place Sam kitchen`.
- Same seed42 schema, Sam sentence: changing kitchen to garden fixes that event.
- Seed42, identical sentence “The room that Sam goes to is the kitchen.” and
  identical people/rooms: schema object book → correct `move Sam kitchen`;
  schema object key → wrong `place Sam kitchen`. The object is absent from the
  movement sentence. This directly exposes sensitivity to irrelevant schema context.

Correctness-flipping swap blocks, summed across wording families:

| Intervention | Seed42 | Seed43 |
|---|---:|---:|
| Active person, same schema | 80/1920 | 36/1920 |
| Object (sentence/schema as applicable) | 12/2640 | 0/2640 |
| Room, same room list | 54/1440 | 24/1440 |
| Schema people order only | 0/2640 | 0/2640 |

A block contains all alternatives for one intervention, with all other grid
factors fixed. Blocks overlap and include mirrored schema orders; they are not
independent statistical trials. Zero correctness flips does not necessarily mean
identical wrong outputs or logits. Trained and lexical forms have no correctness
flips for either seed. Field-level scores and actual paired examples are in the
[verified record](records/entity-swaps-result.json).

122 tests pass. Both parent checkpoints reproduce every saved development event
output; parameters/state dictionaries remain exactly unchanged after inference.
Case regeneration, parent/source/output hashes and saved-output rescoring verified.
Phase-sampled driver197,574,656 bytes (~0.198GB);65,536 tensor bytes remain referenced
at each sample by the loop variable holding the last frozen parameter, until
process exit. Not a continuous memory peak; process completed normally. No active
jobs, training, final-test access or20M changes. Everything local/uncommitted.

The balanced-data training experiment is now completed and rejected as a replacement: see [results](BALANCED_EXTRACTION.md). Current next task: [RESUME.md](RESUME.md).
