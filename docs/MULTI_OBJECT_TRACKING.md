# Two, three and four objects

Protocol fixed before scoring, September25,2026. User authorized support/tests
through four objects. Two people and three rooms remain fixed; canonical
move/place/pickup/drop syntax, legal event sequences only. One person may carry
multiple objects. No new natural-language/GPT/20M experiment or original final test.

Implementation: independent three-slot predicted memory per object, sharing the
same frozen626-parameter drop tracker. Deterministic router broadcasts movement
to all memories and routes place/pickup/drop to the named object. Person memories
must agree; disagreement fails rather than repairing state. Neural transitions
and per-object room readouts remain learned. Non-interference is partly guaranteed
by engineered routing, not newly learned multi-object attention. There is no
training or optimizer; unchanged checkpoints, parameter count and local model.
If frozen reuse fails the strict gates, report failure and stop, no adaptive training.

Both drop seeds42/43 must reproduce all864 existing one-object stories exactly
(two suites432 each), then get EVERY object state and EVERY object room answer
correct at EVERY event of the new suite. Require100% complete stories, pairs and
untouched-object invariance, both seeds, all object-count/length/mode strata.
Finite-test success does not guarantee arbitrary stories. No hidden gold repair.

Fixed generator seed20261008: counts2/3/4, lengths25/100, shared-carrier/split-carriers/
handoff modes,8 counterfactual pairs per cell, original and renamed vocabulary.
Rename controls reverse person/object/room ordering.576 stories,288 trajectories
before renaming; pair endings drop/keep one focus object before carrier movement.
Random legal prefixes include repeated pickups/drops; simulator labels are for
scoring only. Duplicate groups rejected deterministically before inference.
Independently replay labels and compare transformed predictions under renaming.
Test the inference API with poisoned labels, object additions/permutations,
shared-carrier motion, isolated drops/repickups and unknown objects.

One immutable evaluation snapshot, models sequential, CPU,300s supervisor limit.
Save source/data/checkpoint hashes and all predictions; verify unchanged weights,
full prediction replay and one-object compatibility. Add a runnable four-object
example. No model training is implied if frozen shared rules suffice.

Before scoring, also fix a projection check: for every new story, retain its first
1..N-1 objects, remove events addressing other objects but retain every movement,
and compare each retained predicted state/answer at corresponding events. This
checks that adding unrelated object histories does not alter existing predictions.
These are derived invariance checks, not additional independent test stories.

## Completed results

Both frozen seed checkpoints pass. Run `multi-objects-20260925T155024Z-c4278e`.
No optimization, checkpoint changes or parameter growth:626 shared parameters.
This is increased SYSTEM capacity through independent memories and explicit
routing, not evidence of learned joint multi-object management.

| Objects | Stories per seed | All intermediate states/answers correct |
|---|---:|---:|
| 2 | 192 | 192/192 |
| 3 | 192 | 192/192 |
| 4 | 192 | 192/192 |

Each seed:576/576 new stories,36,000/36,000 events (all object states and answers),
288/288 complete counterfactual pairs. All864 previous one-object stories reproduce
saved predictions exactly, including both no-drop and drop suites. All28,216
untouched-object checks pass. Removing unrelated object histories yields1,152
projected stories with57,892 matching event comparisons. Renaming plus reversed
person/object/room order passes288 trajectory pairs /18,000 event comparisons.
Derived projections, renamed cases and paired stories are correlated checks;
these counts are not independent samples or a universal correctness guarantee.

134 tests pass. Full inference replay from copied frozen checkpoints, simulator
label replay, dataset regeneration, all source/data/output/parent hashes, one-object
compatibility and transformation checks verified. CPU only. No final-test access,
GPT/20M changes, active jobs, commits or publication. [Verified record](records/multi-object-result.json).

## Use four objects

From the repository root:

```sh
uv run --frozen python scripts/track_objects.py \
  --checkpoint runs/drop-tracker-20260925T152234Z-960fa3/training_checkpoint.pt \
  --objects key book coin cup --story examples/four-objects.txt
```

[Example story](../examples/four-objects.txt) and [actual model output](records/four-object-demo.json).
Final answers: key garden, book hall, coin garden, cup hall. Maya and Leo each carry
two objects initially; dropping one leaves the other attached to its carrier.
Use `--people` and `--rooms` for another two-person/three-room alphabetic schema.
The CLI accepts one to four distinct declared objects and rejects unsupported
wording/references. Legal action order is still a caller precondition: it does not
yet reject every semantically illegal pickup/drop before neural inference.

Existing one-object CLI and all old model files remain unchanged. Scope beyond
four objects, additional people, richer language and illegal-action validation
require separate contracts/tests; no further run is queued.
