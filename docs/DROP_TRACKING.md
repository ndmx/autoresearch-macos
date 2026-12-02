# Defined-format tracking: dropping an object

User authorized the switch to a defined input format and one useful capability
extension on September25,2026. This supersedes the earlier unfamiliar-language
objective and pause for this bounded experiment. No broader wording training.

Contract: legal stories with exactly two declared people, one object, three rooms.
Four exact sentence forms: “Maya moves to the kitchen.”, “The key is in the kitchen.”,
“Maya picks up the key.”, “Maya drops the key.” Names/rooms are schema references.
The parser is deterministic, not learned NLP. States/room answers are neural
predictions carried forward from the model's own previous state; no oracle repair.
Only legal simulator-generated events are in scope; malformed/type-invalid text
is rejected, but this does not implement a semantic illegal-action safety layer.

Hypothesis: extend the learned entity tracker with the drop action and access to
the subject's previous stored location, enabling it to learn that a dropped object
stays in that room. Existing13 features cannot distinguish candidate rooms based
on the carrier's current location. Add two generic input features: drop indicator
and candidate-equals-subject-previous-value. This is hand-designed relational
scaffolding, not spontaneous rule discovery. Neither feature sets the next state.
Update input13→15; total562→626 parameters. Copy old weights and initialize added
columns to zero, preserving old-action logits at initialization. Readout unchanged.
Use both prior tracker seeds42/43; warm-start weights, fresh AdamW state.

Training: exhaustively enumerate reachable typed local states and legal actions
for the original schema, labeled by the unchanged simulator. Include old actions
as replay, not only drop. All local rule inputs are training-covered; evaluation
measures sequence composition/renaming, NOT unseen local-rule learning. Fixed
5,000 updates or30 CPU training seconds, AdamW .001, batch32, clip1, no weight decay,
one thread. The5,000-step ceiling follows the tiny tracker baseline protocol
(~seconds), not the GPT2,000-step protocol. One20-update smoke then two full runs,
no adaptive extension. Supervisor180sec/run.

First reproduce each frozen parent's saved432-story no-drop stress predictions
exactly, end-to-end from canonical text. Then verify the expanded zero-column model
matches the original on that suite before training. After training require100%
local state/answer correctness,100% complete states/answers on ALL old432 stress
stories and on the new432-story drop suite, and100% both-correct pairs, BOTH seeds.
This strict finite-task gate is not a guarantee outside the tested scope. A failure
rejects the extension and stops the batch without tuning; preserve parent weights.

New suite fixed generator seed20261007: lengths10/25/100; release-and-move-away,
drop/other-person pickup, repeated cycles;12 counterfactual pairs/cell, original
and renamed vocabulary with reversed room candidate order. Paired endings differ
in drop versus keep before the carrier moves away.216 underlying trajectories
before renaming, not432 independent samples. All states/answers simulator-replayed.
No original final-test access, more objects, GPT training,20M changes or publication.
Save immutable source/data/checkpoints/full predictions; verify reload and hashes.

## Completed results

Both warm-started seeds passed the entire strict finite-task gate. Each completed
5,000 CPU updates in about2.10 seconds,156,000 training transitions /624,000
categorical labels. 626 parameters. All624 enumerated local transitions correct:
528 move,48 place,24 pickup,24 drop. Before training, both expanded models got
0/24 drop transitions right; afterward24/24. The zero-weight control got0/432 new
story final answers correct. These controls support a contribution from learned
weights; the parser and relational representation remain hand-designed.

| Check | Seed42 | Seed43 |
|---|---:|---:|
| Existing no-drop stories: all states AND answers | 432/432 | 432/432 |
| New drop stories: all states AND answers | 432/432 | 432/432 |
| New drop pairs: both final answers | 216/216 | 216/216 |
| New drop event states and room answers | 19440/19440 | 19440/19440 |

New-suite final answers before training216/432, after432/432; complete trajectories
before90/432, after432/432 for both. Every length/mode/vocabulary stratum passed.
Each suite has216 underlying trajectories before renaming; these are related
checks, not432 independent trials. Local transition rules were exhaustively
included in training. This establishes tested sequence composition and renaming
within the fixed domain, not unseen-rule discovery or unrestricted language.

Runs:
- Packaging smoke failed before training: `drop-tracker-20260925T152128Z-ec8333`.
  Snapshot omitted experiment.json required by a transitive import; fixed packaging,
  preserved the failed snapshot. No parameter/learning-rule changes for the retry.
- Successful20-update pipeline smoke: `drop-tracker-20260925T152207Z-03554f`.
- Seed42: `drop-tracker-20260925T152234Z-960fa3`.
- Seed43: `drop-tracker-20260925T152306Z-abb074`.

Generator construction initially detected duplicate short stories before model
scoring. It now deterministically rejects duplicate story groups, up to1000
attempts/cell, rather than counting duplicates as separate cases. User deferred
the prediction choice; no prediction is attributed to them.

130 tests pass. Both original frozen parents reproduced the saved432-story stress
predictions exactly. Expanded initialization preserved these outputs before any
training. Full old/new outputs replay identically after reload and in independent
verification; simulator labels regenerated, source/data/output/parent hashes,
optimizer counters and batch/label accounting verified. Both checkpoints remain
CPU-only for training/inference. No GPU driver allocation experiment was involved.
Old sources/weights, GPT extractors and20M model remain unchanged; final test unopened.
Everything local/uncommitted, no active runs. Ignored checkpoints/data are not
Git-backed. [Verified results](records/drop-tracker-result.json).

## Try the capability

From the repository root:

```sh
uv run --frozen python scripts/track_canonical.py \
  --checkpoint runs/drop-tracker-20260925T152234Z-960fa3/training_checkpoint.pt \
  --story examples/drop-story.txt
```

The [example story](../examples/drop-story.txt) shows Maya dropping the key in the
garden, leaving, and Leo picking it up and taking it to the kitchen. The actual
[model output](records/drop-demo.json) keeps the key loose in the garden until
Leo picks it up. `columns` identifies the three state slots; the object slot holds
a person's name while carried and a room after dropping. The JSON includes each
predicted state and room answer. No simulator is called by the inference path.
Use legal events and the four documented sentence forms; broader phrasing is
rejected rather than sent through the unreliable language extractor.

The user subsequently requested support through four objects. That extension is now verified using frozen shared rules: [multi-object results](MULTI_OBJECT_TRACKING.md).
