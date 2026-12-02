# Entity-memory architecture pilot

Protocol declared September 25, 2026, before training. User explicitly chose to
skip data expansion and investigate representation/architecture.

## Change and hypothesis

Replace the text-generating GPT with a small typed entity-memory model. Three
slots store two person locations and one object's room/holder. The event parser
recognizes ONLY our three canonical move/place/pickup templates; it supplies event
roles, not the correct next state. Names and rooms become references with shared
weights, not learned identity embeddings. People cannot point to people (type mask).

A shared MLP scores each possible next value for each entity using 13 equality/type
features: entity/candidate kind, event action, event role matches, and whether the
candidate is the entity's current value. Its argmax updates the state. No if-move
assignment, if-pickup ownership update, simulator call or gold state is used at
inference. A separate shared MLP scores room candidates using object/holder graph
adjacency and each node's candidate-room match, pooling node scores. It must learn
which node matters; the returned answer is its argmax, never a simulator readout.

This builds in strong task structure: exact template parsing, entity references,
locality, categorical outputs, name/room weight sharing and a holder-adjacency
feature. This is a domain-specific neural tracker, NOT a general language model
or proof that a network discovered the entire world algorithm unaided. Relational
structure and shared computation are motivated by [Battaglia et al. (2018)](https://arxiv.org/abs/1806.01261);
this small custom scorer is not a reproduction of their graph-network experiments.

Hypothesis: name-independent local updates and a dedicated learned readout transfer
better to the original held-out roles and setup orders without expanding data.
Same carrier-orders-v1's 672 training / 672 dev stories and all 3,360 training transitions.
The earlier exact-input overlap audit still describes literal inputs. Feature tying
collapses additional name-equivalent cases: report unique feature inputs and dev
feature overlap; do not call an already-seen feature vector a novel learned rule.

## Fixed experiment and checks

Two fresh seeds 42/43, 5,000 supervised updates each or 120 CPU training seconds,
whichever comes first. One CPU thread, AdamW .001, batch 16, no weight decay, clip 1.
Update MLP hidden 32; readout hidden 16. Sum of mean state cross-entropy and answer
cross-entropy. Both components train on simulator-labelled TRAINING transitions.
Readout trains on correct next states; chained evaluation uses predicted states.
No extra data, adaptive runs, RL or final-test access. CPU smoke 2 updates precedes
full runs; supervisor adds 120 evaluation seconds and normal 30-second stop grace.
No MPS/GPU allocations are needed for this tiny architecture.

Primary evaluation: own-state five-event rollouts, every state and final answer,
individual answers and both-correct pairs, same story categories. Secondary:
isolated updates given gold previous states, same seen/unseen literal-input groups.
Save untrained rollout, trained rollout, and zero-weight control scores to establish
that the learned parameters matter. No control is trained on development examples.

Same answer gate: >=95% training pairs; EACH dev group >=95% individual and >=90%
paired answers. Tracking gate: EACH group >=95% all five states and final answer.
Require both seeds to pass all gates. Strict checkpoint reload must reproduce all
dev histories. Hash inputs, code and outputs; save Adam/RNG/batch state. This is a
fresh architecture experiment, not a compatible continuation of GPT checkpoints.

Compare to answer-only and one-event GPT baselines as an operational comparison;
parameter counts, representation, losses, compute, parser and output constraints
change. Success would establish a useful structured specialist on these limited
templates, not general language understanding, legality checking, drops, additional
entities or final-test performance. Do not silently substitute a hand-coded solver.

## Pre-training representation audit

Training has eight unique full update-feature patterns and fifteen unique entity
update patterns after candidate/entity permutation normalization. Dev has 2,352/3,360
already-seen full patterns. All 10,080 dev entity inputs is a seen local pattern.
Thus the remaining 1,008 full inputs test recombination of already-seen primitives,
not discovery of a novel primitive. The unchanged textual/story holdouts still
matter, but name sharing intentionally removes much of their former difficulty.
This finding was recorded before training, not used to select a winning run.

93 tests pass, including name invariance, person/room permutation equivariance,
parser rejection of unsupported events, own-state reuse, no gold metadata access,
zero-weight failure and gradients reaching both heads.

## Result: both structured models pass this development benchmark

Both seeds completed all 5,000 updates and passed every predeclared answer/tracking
gate. Both get all 672 training stories AND all 672 development stories correct,
including every intermediate state and every intermediate/final answer. Dev has
336 both-correct pairs. Every category is perfect: unseen roles 168/168 stories,
unseen setup order 336/336, and both unseen 168/168. Isolated gold-state diagnostics
also get all 3,360 transitions right, including 2,208 literally unseen inputs.

| Metric | Seed 42 GPT transitions | Seed 43 GPT transitions | Entity model, both seeds |
| --- | --- | --- | --- |
| Dev final answer | 71.3% | 62.1% | 100% |
| Dev all states + final answer | 11.9% | 14.3% | 100% |
| Dev both-correct pairs | 63.4% | 60.1% | 100% |
| Train all states + answers | 100% | 100% | 100% |
| Parameters | 3,539,012 | 3,539,012 | 562 |

The earlier answer-only GPT had 96.1%/95.7% dev individual accuracy and 93.5%/91.4%
pair accuracy. All complete source stories and the 3,360 supervised transitions are
byte-identical to the one-event GPT run inputs. No more examples were added.

### What was learned versus provided

Learned: 562 weights and biases in two shared MLPs. Both heads changed, their Adam
counters are 5,000, and both have training gradients. Replaying the same pipeline
with either initial random weights or all-zero weights gives 0/672 correct dev
final answers in both seeds. Thus our supplied parser/representation alone is not
returning simulator answers, and successful parameter settings matter.

Provided: canonical sentence parsing, typed slots, equality features, current-state
storage, identity-independent weight sharing, legal output types, and graph adjacency
for readout. No general language understanding, legality checking or learned parser
has been demonstrated. The relation features make the correct computation much
easier to learn; do not describe the result as discovery of the entire algorithm
without scaffolding. Zero-weight failure does not remove that qualification.

All dev entity-level update patterns are seen after symmetry normalization. The
100% result demonstrates recombination of learned local operations across held-out
stories under this representation. It does not demonstrate transfer to an unseen
primitive, arbitrary graph, additional objects, drops or a new language format.
The transformed feature space is intentionally easier than the textual one; do not
claim an equal-difficulty or compute-matched victory over GPT. The architecture and
representation changed together, so this does not isolate which feature was decisive.

### Reproducibility and resources

- CPU smoke: `entity-tracker-20260925T125754Z-d9b830`, two updates, both heads changed,
  all 12 reloaded dev histories matched; hashes and Adam counters verified.
- Seed 42: `entity-tracker-20260925T125828Z-7c657a`, 5,000 updates, 1.964 training seconds.
- Seed 43: `entity-tracker-20260925T125903Z-85331d`, 5,000 updates, 1.951 training seconds.
- Each run supervised 320,000 categorical targets (three state labels plus one
  room label per example). These are NOT text-token counts. Reported seconds are
  the training loop only, excluding preparation and evaluation.
- CPU-only single-thread execution; no GPU model tensors. This does not measure
  or resolve driver behavior for larger GPT/MPS runs. No process peak RAM measured.
- 93 tests pass. All source/input/output hashes, unchanged data and teaching pack,
  overlap/feature audits, scores, 5,000 Adam/batch counts and changed heads verified.
  The report reruns all 672 trained dev histories, all 3,360 isolated predictions,
  both controls and strict checkpoint load; all match the saved raw predictions.
- Full training-state checkpoints saved. This new runner is fresh-run only: no
  resume CLI has been implemented for it. Prior GPT continuation remains available.
- Final test untouched, no assistant training, commits, pushes or further runs.

[Full result](records/entity-tracker-result.json),
[smoke](records/entity-tracker-smoke.json).

```sh
uv run --frozen python scripts/train_entity_tracker.py --config experiments/entity-tracker-seed42.json --check
uv run --frozen python scripts/report_entity_tracker.py entity-tracker-20260925T125828Z-7c657a entity-tracker-20260925T125903Z-85331d
```

Next proposed task: freeze these weights and design an independent stress evaluation
within the supported move/place/pickup domain: longer sequences, repeated moves,
new entity names, and new room names. Audit coverage and compare all intermediate
states. Extend the evaluation wrapper beyond its current five-event assumption,
not the learned model or training data, and keep the reserved final test unopened.
Do not add drops/multiple objects silently; they need a separately specified model
and training/evaluation protocol. This stress check is not yet implemented or run.

The proposed [frozen long-story stress evaluation](ENTITY_STRESS.md) is now complete:
both models pass lengths up to 100 events, including four unseen local structural
patterns, without retraining. Earlier checkpoints and five-event results are unchanged.
