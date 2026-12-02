# Event-by-event state-table training

Protocol declared before training, September 25, 2026. User authorized a learned,
checkable update after each event. This is supervised trace training, not RL or
an inference-time simulator tool. Earlier final-state targets remain immutable.

Keep carrier-orders-v1's 672 training and 672 dev stories unchanged. For each of
five events output a row: step, first person's room, second person's room, object
position. People columns are alphabetically ordered names extracted solely from
the visible story. Object position is its holder if carried, otherwise its room,
or unknown when not yet established. This compact state represents ownership
without conflating it with a loose object's room. End with a generated Answer.
Every training target is produced and checked by simulator replay. Preserve
unchanged people/state at each step. No prefixes become separate training rows
and no evaluation targets are used for weight updates. Natural shared prefixes
are possible; comparisons use whole held-out stories and paired final answers.

At evaluation the model generates its entire trace and answer, conditioned on
its own generated tokens. No gold intermediate states are supplied. Strict parser
requires five numbered rows and one Answer line; malformed output fails final
scoring. Score all traces, each step, first error step, final state, agreement
between generated final state and generated answer, and final answers/pairs.
The diagnostic readout never replaces the neural final answer.

Exactly two fresh runs, seeds 42/43, 5,000 updates / 600 training seconds each,
sequentially. Same 3.54M two-layer model, AdamW .001, batch 16, tokenizer and 512
context. Output cap 80; preflight rejects truncation. Supervisor adds 300 seconds
for evaluation plus 30-second stop grace. Two-update GPU smoke precedes full
runs; smoke is pipeline validation, not learning evidence. Preserve full Adam,
RNG and batch-cursor checkpoint support. Do not warm-start from earlier failed
models because this comparison changes the target format.

Hypothesis: complete per-event states improve preservation of other people's
locations and composition of holder with location. Compare each seed to its
5,000-update answer-only AND final-state-only baselines. Same updates, not equal
loss-token compute; longer targets and revised instructions are part of the change.
No adaptive extra updates/seeds. Original gate: >=95% training final-answer pairs;
EACH dev group >=95% individual AND >=90% final-answer pairs. Additional trace
gate: >=95% all-five-states-plus-answer correct in EACH dev group. Claim reliable
trace learning across tested seeds only if both seeds pass both gates.
If not, retain results and diagnose first-error steps before more changes.
Final test, general assistant pilot and sibling repositories remain untouched.

### Evaluation resource correction before full runs

The first smoke snapshot `tracking-trace-20260925T114702Z-1849e0` was manually
interrupted during final evaluation after its two-update checkpoint was saved.
Long untrained generations were slow; no out-of-memory exception was observed.
Do not call it a successful smoke or discard its snapshot. Before full runs,
changed only evaluation resource handling: a small pipeline-smoke subset (four
rows per category), fresh-model initial evaluation capped at 16 examples, and
cache cleanup after 64-example evaluation chunks preserving 16-example batches.
Full final train/dev evaluation remains 672 examples each. Resume still verifies
ALL parent dev predictions before updating. Output cap/model/optimizer/training
budget unchanged. The new smoke is rerun before any full comparison.

The revised subset smoke `tracking-trace-20260925T115041Z-094955` completed
and matched all 12 reloaded dev outputs. Its `reload_examples: 16` field is a
metadata bug (only 12 examples exist); the current runner reports the actual
count. Phase sampling exposed up to 18,241,961,984 driver bytes despite cleanup
between example chunks. End tensors were zero and driver bytes 634,273,792.
Before full runs, added cache cleanup every eight generated tokens as well,
including reload evaluation. The unchanged greedy algorithm and batch boundaries
match the original decoder in CPU tests. A new resource smoke measures this fix.

The resource smoke `tracking-trace-20260925T115623Z-cfd542` passed: two updates,
12/12 raw generations matched after checkpoint reload; full input/output hashes
verified. Maximum sampled driver allocation was 2,915,975,168 bytes, ending at
634,273,792 driver bytes and zero live tensors. This supports the bounded pilot,
not arbitrary larger runs. [Smoke record](records/tracking-trace-smoke.json).

### A diagnostic example (seed 42)

Story: key placed in kitchen; Maya enters kitchen; Nora enters kitchen; Maya
picks up key; Nora moves to garden. Columns are Maya, Nora, key.
After the first event the correct row is `1 unknown unknown kitchen`. The model
instead writes `1 kitchen unknown unknown`, matching a familiar person-first
setup. It later recovers and answers `kitchen` correctly. This is direct evidence
that a correct answer does not establish correct intermediate state tracking.
On an unseen Maya/Leo role pair, it can instead assign the key to Leo at pickup,
then correctly follow that *incorrect* holder to the garden. Both are generated
model outputs, not simulator-produced answers.

## Measured outcome

Both fixed runs completed all 5,000 updates. Neither passes the original answer
gates or the added trace gates in any dev category; both fit every training state
and answer (672/672). Do not promote this target format as an accuracy improvement.

Final-answer both-correct pair accuracy, using the predeclared strict trace parser:

| Held-out group | Seed 42 answer / final-state / trace | Seed 43 answer / final-state / trace |
| --- | --- | --- |
| Unseen roles | 95.2% / 45.2% / 54.8% | 100.0% / 75.0% / 59.5% |
| Unseen order | 98.2% / 100.0% / 92.9% | 84.5% / 100.0% / 82.7% |
| Both unseen | 82.1% / 44.0% / 54.8% | 96.4% / 75.0% / 56.0% |
| All held-out | 93.5% / 72.3% / 73.8% | 91.4% / 87.5% / 70.2% |

The strict metric scores malformed traces as incorrect answers. To separate
format from answer content, a **post-hoc diagnostic** extracts exactly one
`Answer: word` line without requiring a valid table. This does not replace or
relax the predeclared gates. Its individual accuracy is 565/672 (84.1%) and
598/672 (89.0%), versus answer-only baselines 646/672 (96.1%) and 643/672 (95.7%).
Diagnostic pair accuracy is 254/336 (75.6%) and 280/336 (83.3%). Thus the regression
is not only a formatting penalty. Strict individual accuracy is 551/672 (82.0%)
and 531/672 (79.0%).

| Trace check | Seed 42 | Seed 43 |
| --- | --- | --- |
| Valid format | 651/672 | 583/672 |
| Every state correct | 104/672 | 80/672 |
| Every state and answer correct | 96/672 (14.3%) | 80/672 (11.9%) |
| Every state and answer, unseen roles | 96/168 | 80/168 |
| Every state and answer, unseen order | 0/336 | 0/336 |
| Every state and answer, both unseen | 0/168 | 0/168 |
| Final state correct | 523/672 | 505/672 |
| Own final state agrees with own answer | 603/672 | 507/672 |

Among syntactically valid traces, first errors occur at steps 1/2/3/4/5 in
483/0/0/36/28 examples for seed 42 and 438/59/0/6/0 for seed 43. The remaining
21/89 malformed traces are reported separately, not assigned an error step.
Every valid unseen-order trace already fails at step 1; many later recover to
correct states. This supports diagnosing dependence on familiar setup patterns,
not claiming that every wrong answer is caused by an earlier generated error.
A visible trace is a model output, not proof of its internal causal computation.

### Evidence and resources

- Seed 42: `tracking-trace-20260925T115734Z-5e4a77`, 262.05 training seconds,
  3,440,009 supervised tokens.
- Seed 43: `tracking-trace-20260925T120506Z-38cbf5`, 266.12 training seconds,
  3,439,947 supervised tokens.
- Same 3,539,012 parameters and 672/672 train/dev stories as both baselines.
  About 14.3 times the answer-only target tokens; update-matched, not compute-matched.
  Max prompt 129, training 183, target 55 tokens; context 512, output cap 80.
- 79 tests pass. Saved input/output hashes verified; train/dev scores recomputed;
  data/tokenizer/model/optimizer match baselines. Both checkpoints contain 5,000
  Adam updates and 5,000 sampled batches. All 16 reload generations match per run.
- Maximum sampled driver allocations 5,537,513,472 / 5,536,382,976 bytes;
  end live tensor bytes 0, driver 2,116,206,592 / 2,117,173,248 bytes. Phase/token
  samples are not continuous peaks or guarantees for larger runs. No OOM observed.
- [Full scores and erroneous generations](records/tracking-trace-result.json),
  [teaching manifest](records/tracking-trace-manifest.json),
  [smoke provenance](records/tracking-trace-smoke.json).

Recompute the report from immutable snapshots:

```sh
uv run --frozen python scripts/report_tracking_trace.py tracking-trace-20260925T115734Z-5e4a77 tracking-trace-20260925T120506Z-38cbf5
```

These are supervised updates with free-running evaluation, not RL, automated
practice/retraining, or inference-time simulator lookup. The full story remains
visible during generation. Only two seeds and correlated development templates
were tested; this does not establish that reasoning training generally cannot help.
Final test and separate assistant pilot remain untouched. No more runs queued.

Next proposed experiment: isolate `previous state + one observed event -> next
state`, using only allowed training stories and preserving held-out combinations.
First audit transition/prefix overlap so future evaluation targets cannot enter
training. Then evaluate chaining the model's own predicted states; never supply
gold intermediate states during end-to-end evaluation. Declare a bounded protocol
before training. This is a proposal, not an implemented or successful curriculum.

The subsequent [one-event transition experiment](TRACKING_TRANSITIONS.md) is
complete. It measured local updates and own-state chaining separately; neither
seed reached reliable whole-story tracking. These trace runs remain unchanged.
