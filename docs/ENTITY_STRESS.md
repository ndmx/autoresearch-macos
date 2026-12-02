# Frozen entity tracker stress evaluation

Protocol declared before model evaluation, September 25, 2026. User approved freezing
the existing two learned checkpoints and testing beyond five-event templates.
No new training, optimizer steps, parameter edits or architectural changes.

Generate 432 stories: lengths 10/25/100 × three setup modes × 12 counterfactual pairs
× two variants × original/renamed vocabulary. Modes: early pickup, late pickup,
late placement (object initially unknown). Include random repeated moves, including
same-room moves. Every pair shares all but the last event; the holder moves in one
and the other person moves in the other, with different correct final answers.
Renaming changes all people/object/room names and reverses room candidate order;
report it as a metamorphic check, not 432 independent trajectories. There are 216
base trajectories, 108 base pairs. Dataset seed 20260925, fixed before scoring.

Simulator validates legal events and supplies labels only for evaluation. Inference
receives schema and observed text and uses its own predicted state. Only a NEW
variable-length evaluation wrapper is added; the original five-event runner,
network, parser, feature construction, checkpoints and training data stay unchanged.
Stay within two people/one object/three rooms and move/place/pickup grammar. No drops,
free-form text or additional entities. The reserved original final test is unopened.

Audit full-story disjointness against original train/dev and measure structural
feature overlap against training before evaluation. Renamed equivalents and shared
local patterns are disclosed. Labels do not enter training or neural inference.

Score every state and answer, first failure, final answers and both-correct pairs,
per length/mode/vocabulary. Gate: BOTH frozen seeds achieve >=95% all-states-and-answers
and >=95% final answers in EACH length/mode/vocabulary cell, plus >=90% overall pairs.
Require mapped-back renamed predictions to match original predictions exactly.
Record checkpoint hashes before/after and compare all tensors unchanged. Save an
immutable dataset and evaluation snapshot, raw predictions, code, parent provenance,
coverage audit and score record. CPU only, one thread, one evaluation per checkpoint;
180-second supervised wall budget plus standard stop grace. No adaptive cases,
retraining, extra seeds or retuning after seeing results.

User prediction before scoring: "It stays reliable because the same local rules
repeat." Pre-evaluation audit: 432 stories / 19,440 events, no full story overlaps
with original train/dev. Of 47 full structural inputs, 39 were not in training;
of 19 local entity patterns, four are new. Seen local instances are 48,384/58,320;
seen full inputs 5,060/19,440. There are 5,912 events with no state change (including
same-room moves). These counts come from gold labels for auditing only. No new
examples are used for training. 97 tests pass before evaluation.

## Result: prediction supported within this tested domain

Both frozen seeds pass every gate with no training or parameter changes.

| Story length | Stories per seed | All states and answers correct, each seed |
| --- | --- | --- |
| 10 events | 144 | 144/144 (100%) |
| 25 events | 144 | 144/144 (100%) |
| 100 events | 144 | 144/144 (100%) |

Each model gets 432/432 final answers, 19,440/19,440 state updates AND intermediate
answers correct, and 216/216 both-correct pairs. Every setup/vocabulary cell passes.
All 216 original/renamed trajectory comparisons match at all 9,720 corresponding
events, including room-candidate reordering. Remember that renamed trajectories
are paired metamorphic checks: there are 216 base trajectories and 108 base pairs,
not 432 statistically independent trials. No confidence interval is claimed.

Four of the 19 local structural patterns were absent from training; 39 of 47 full
patterns were absent. This goes beyond the original benchmark's recombination of
entirely seen entity patterns. It still covers a narrow, finite feature domain,
not arbitrary reasoning or unseen actions. 5,912 events leave the correct state
unchanged, covering repeated/same-room moves. No error accumulation was observed
through 100 events on this fixed sample; arbitrary lengths are not established.

### Provenance and verification

Evaluation snapshot: `entity-stress-20260925T131134Z-d53b82`.
Parents remain `entity-tracker-20260925T125828Z-7c657a` (seed 42) and
`entity-tracker-20260925T125903Z-85331d` (seed 43).

97 tests pass. Dataset reproduces exactly from seed 20260925. Every label was
replayed through the simulator; full-story overlap with original train/dev is zero.
Input/output hashes, parent checkpoint hashes before/after, unchanged model source,
all tensor equality, zero optimizer updates, all scores, structural coverage and
renaming comparisons verified. The verifier recomputes scoring from saved model
outputs; evaluation itself checks every model tensor remains unchanged. No new
training, optimizer or model adaptation. Final test remains unopened.

[Full scores, coverage and verification](records/entity-stress-result.json).
Raw story data and both complete prediction histories are in the immutable run.

```sh
uv run --frozen python scripts/evaluate_entity_stress.py --check
uv run --frozen python scripts/verify_entity_stress.py runs/entity-stress-20260925T131134Z-d53b82
```

This supports the user's prediction that repeated local rules can remain reliable
on longer stories for this structured model. It does not establish free-form
language understanding, illegal-event handling, drops, extra objects/people, or
a general-purpose assistant. Only the evaluation wrapper changed, not the model.

Next proposed capability: define a bounded drop-action extension with legal
training examples and a new held-out protocol while retaining these frozen-model
checks as regression evidence. The current parser intentionally rejects drops;
this extension is not implemented or authorized as an automatic extra run.
