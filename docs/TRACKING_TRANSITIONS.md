# One-event state transition experiment

Protocol declared September 25, 2026, before training. User authorized the prior
recommendation and predicts: **It tracks whole stories reliably.**

## Hypothesis and representation

Teaching `previous state + one observed event -> next state` will reduce reliance
on memorized story order. Keep the 3,539,012-parameter GPT, tokenizer, optimizer,
original story splits and seeds. Change the learning problem to local transitions.
Each output contains three state values and a neural `Answer: room` for the
object's current location. People columns are alphabetic names; object value is
holder when carried, otherwise room/unknown. Names and question are schema known
at story start; later events are not present in the prompt. No step index is given.

Training uses correct simulator states from ONLY the original 672 training stories:
3,360 transition instances, 870 unique inputs. Preserve duplicate frequency from
stories rather than deduplicate. No new stories or dev-derived targets enter training.
Whole train/dev stories remain disjoint. Reuse of local operations is expected:
1,152 of 3,360 dev transition instances have exact training inputs; 2,208 do not.
All 840 transitions in the both-unseen group are unseen inputs. Prefix and local
input overlap are reported separately in the manifest. These are compositional
story holdouts, not a claim that every dev operation is unseen.

## Evaluation and gates

Primary evaluation starts all locations/ownership unknown and feeds one observed
event at a time. Every subsequent prompt uses the model's OWN previous state.
No simulator correction, gold previous state, future event or deterministic answer
replacement is supplied. A malformed or out-of-vocabulary output terminates that
story as a failure; valid but incorrect states continue. Final answer is the fifth
model-generated Answer line. Store every input state, event and raw output.

Separately measure one-step generation with a correct previous state for all
3,360 dev transitions. Report seen/unseen inputs, event position and story category.
This gold-state diagnostic is NOT end-to-end performance and causes no updates.
It distinguishes local-rule errors from errors compounded by chaining.

Predeclared answer gate: >=95% training both-correct pairs, and EACH dev group
>=95% individual answers AND >=90% both-correct pairs. Tracking gate: >=95% stories
with all five states and final answer correct in EACH group. Report all intermediate
answers too. Reliable whole-story tracking requires both seeds to pass both gates.
Compare to the prior answer-only, final-state-only and full-trace baselines; do not
select best categories across seeds or relax gates after looking at results.

## Fixed budget and limits

Two fresh runs, seeds 42/43, exactly 5,000 updates or 600 training seconds each,
whichever comes first, sequentially. AdamW .001, batch 16, float32, context 512,
clip 1, no weight decay. Output cap 24, observed maximum target 16 / prompt 79 / training 93
 tokens. Preflight rejects truncation; generated-state prompts are checked too.
A two-update subset GPU smoke precedes full runs. Supervisor allows 600 additional
seconds for the three evaluation passes and checkpoint reload, plus normal 30-second
stop grace. No adaptive extension, extra seeds, RL or final-test access.

Use existing eight-generated-token and chunk-boundary MPS cleanup. Save immutable
inputs/source/config, full optimizer/RNG/batch checkpoint, raw generations, overlap
audit and per-phase memory readings. Retain continuation support but train fresh
because targets change. Old runner code/snapshots remain untouched.

This is a factorization experiment, not compute-matched: five local training
examples replace one whole-story example, inference uses five model calls and an
external state buffer, and each target now includes the current answer. It cannot
prove internal reasoning or generalize beyond the two-person/five-event domain
without new tests. The separate general-assistant pilot remains untouched.

## Pipeline verification

86 tests pass, including exact five-step simulated routing, reuse of deliberately
wrong predicted states, exclusion of gold metadata and future events from prompts,
no answer replacement, malformed-output stopping, pair-aware scoring and overlap
audits. The two-update smoke `tracking-transition-20260925T122657Z-d5b190` verified
checkpoint Adam counters, saved hashes and all 12 reloaded dev outputs. Its maximum
sampled driver allocation was 1,342,488,576 bytes; end live tensors 0, driver 184,860,672.
Untrained outputs were invalid, so the neural smoke stopped at event 1; five-event
routing is covered by unit tests and will be exercised by the full evaluations.
[Smoke record](records/tracking-transition-smoke.json),
[training manifest and overlap audit](records/tracking-transition-manifest.json).

## Diagnostic examples from seed 42

Correct state does not guarantee correct answer. With columns `Leo Maya key`,
state `kitchen kitchen Maya`, and event `Leo moves to the garden.`, the model
produces the correct new state `garden kitchen Maya` but answers `garden`.
The correct answer is `kitchen`: Maya still holds the key. This is an isolated
update given a gold starting state, so earlier chained errors cannot explain it.

At an unseen object-first setup, columns `Maya Nora key`, all-unknown state, and
`The key is in the kitchen.`, the model instead produces:

```text
unknown kitchen unknown
Answer:
Answer: kitchen
```

The correct output is `unknown unknown kitchen` and `Answer: kitchen`. The model
both fills the wrong field and emits an invalid format; fixing formatting alone
would not establish a correct state update. These cases are diagnostic examples,
not additions to the training data.

## Outcome: prediction not supported

Both fixed runs finished 5,000 updates. Both reproduce every training state and
answer correctly in chained evaluation (672/672). Neither passes any held-out
answer or tracking gate. The user's prediction of reliable whole-story tracking
was not supported. This representation should not replace the answer-only baseline.

| Metric | Seed 42 | Seed 43 |
| --- | --- | --- |
| Held-out final answers | 479/672 (71.3%) | 417/672 (62.1%) |
| Held-out complete state sequence + final answer | 80/672 (11.9%) | 96/672 (14.3%) |
| Valid outputs through all five events | 532/672 | 514/672 |
| Isolated update + answer, seen input, gold previous state | 1152/1152 (100%) | 1152/1152 (100%) |
| Isolated update + answer, unseen input, gold previous state | 1064/2208 (48.2%) | 1124/2208 (50.9%) |
| Isolated update + answer, all inputs, gold previous state | 2216/3360 (66.0%) | 2276/3360 (67.7%) |
| Isolated pickup state + answer, gold previous state | 672/672 (100%) | 648/672 (96.4%) |

Gold-state diagnostic percentages are local transition instances, not autonomous
stories. Repeated inputs count with their natural frequency; uniqueness and overlap
are recorded separately. These diagnostic successes must not be reported as
whole-story accuracy. In particular, some pickup updates generalize to unseen
inputs, so this is not evidence that the model learned nothing.

Final-answer both-correct pair comparison (strict scoring):

| Held-out group | Seed 42 answer-only / full-trace / one-event | Seed 43 answer-only / full-trace / one-event |
| --- | --- | --- |
| Unseen roles | 95.2% / 54.8% / 64.3% | 100.0% / 59.5% / 73.8% |
| Unseen order | 98.2% / 92.9% / 71.4% | 84.5% / 82.7% / 58.9% |
| Both unseen | 82.1% / 54.8% / 46.4% | 96.4% / 56.0% / 48.8% |
| All held-out | 93.5% / 73.8% / 63.4% | 91.4% / 70.2% / 60.1% |

Original answer-only individual accuracies were 96.1%/95.7%. Final-state-only pair
accuracy was 72.3%/87.5%; the one-event runs are lower at 63.4%/60.1%. Formats,
training examples, target tokens and inference calls differ; this is an operational
comparison at matched update count, not a claim of equal compute or an isolated
architecture effect. All previous baseline snapshots and scores remain intact.

### What the diagnostic establishes

Both seeds get all 504 object-first held-out stories wrong at the first state,
including syntactically valid outputs. Neither gets any complete unseen-order or
both-unseen state sequence right. First state errors at steps 1/2/3/4/5:
504/0/0/0/66 (seed 42), 504/0/0/12/45 (seed 43). Invalid/terminated states are included
as errors; unlike the old full-trace metric, no missing step is silently omitted.

A post-hoc TRAINING-ONLY coverage check found 672 placement transitions, but zero
with both people's locations unknown. That is exactly the difficult object-first
setup withheld by the original order experiment. The holdout is intentional,
not a broken test: it asks the model to transfer a rule to a new starting state.
This model does not do so. Do not copy dev examples into training to erase the gap.

Isolated-update failures show that accumulated errors alone cannot explain the
outcome. Chaining adds failures: seed 43 has only 20 invalid isolated outputs but 158
incomplete stories when previous predictions are reused. A correct state can also
produce a wrong neural answer, as the example above shows. Pickup/general movement
success is partial progress, not a reliable general transition algorithm.

### Verified runs and resources

- Seed42: `tracking-transition-20260925T122743Z-f0e323`, 189.34 training seconds,
  888,039 supervised tokens; maximum sampled driver 2,888,925,184 bytes, end driver
  640,778,240 bytes, live tensors 0.
- Seed43: `tracking-transition-20260925T123543Z-710122`, 197.76 training seconds,
  888,017 supervised tokens; maximum sampled driver 2,883,928,064 bytes, end driver
  640,253,952 bytes, live tensors 0.
- Same 3,539,012-parameter model, tokenizer, optimizer and story splits as baselines.
  More target tokens than answer-only (~240k), fewer than full-trace (~3.44M).
  3,360 training examples rather than 672, with five inference calls and an external
  buffer holding neural states. No update/time-budget extension.
- 86 tests pass. Source/input/output/checkpoint hashes verified. Training export
  and overlap audit reproduce. All chained and isolated scores recomputed. Every
  Adam counter and batch count is 5,000. Reloaded histories for first 16 stories
  match exactly, including premature failure in four seed 43 reload stories.
- Memory samples are not continuous peaks or guarantees for larger runs. No OOM
  observed. No RL, automatic practice loop, final-test access or assistant training.

[Full record](records/tracking-transition-result.json),
[manifest](records/tracking-transition-manifest.json),
[smoke](records/tracking-transition-smoke.json).

Reproduce the verified report:

```sh
uv run --frozen python scripts/report_tracking_transition.py tracking-transition-20260925T122743Z-f0e323 tracking-transition-20260925T123543Z-710122
```

Next proposed task: design a balanced dataset of legal previous-state/event pairs,
covering unknown/known locations, ownership and irrelevant-person moves, with a
fresh disjoint evaluation protocol. Audit exact transition and whole-story overlap
before any training. Keep original checks as historical diagnostics and explicitly
record if their formerly withheld primitives become training-covered; never count
that as improvement on an unchanged holdout. Test rule coverage before another
longer run. This is a proposal only; no further runs are queued.

The user subsequently skipped balanced data expansion and chose a
[structured entity-memory architecture](ENTITY_TRACKER.md). It passes the current
development gates with strong explicit representation and unchanged training data;
these GPT baselines and their failed results remain intact.
