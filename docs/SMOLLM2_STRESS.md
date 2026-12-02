# Frozen tracking stress checks, serial order

User authorized all proposed checks one by one. No training, architecture or data
changes to models. Both saved160-update adapters; familiar vocabulary and grammar.
Freeze this entire pack and criteria before outputs.
Active means directly manipulated by pickup/drop/transfer; a passive object may
move implicitly with its carrier. Original final test unopened.

1. Order:8 matched scenarios,4 events each, one active object. Reorder legally
   independent events; same event multiset and identical final world.16 questions
   per condition per seed. Tests position/order robustness, not all legal permutations.
2. Length: same8 baselines at4,8,16 events. Insert4-event closed cycles involving
   transfers and movement; same final world, one active object, vocabulary and four
   core events. Setup sentences excluded from event count. This tests robustness
   to longer legal histories; it does not isolate length from repetition or prove
   arbitrary long-horizon tracking.4-event outputs should reproduce order baseline.
3. Objects:8 new matched scenarios,8 events each. Compare one active object (second
   present but passive) versus two active objects grouped versus interleaved pickups.
   All include two object names, so this isolates active state updates, not vocabulary
   count. Primary object answers remain identical. Grouped/interleaved conditions
   have same events/final world; interleaving changes only drop/pickup order. Four
   scenarios drop primary object, four drop secondary. Query both objects, reporting
   primary16 questions separately and all32 questions per condition. Single-active
   controls replace secondary drop/pickup with person moves; event semantics differ,
   a necessary and disclosed manipulation of active objects.

Structured simulator checks legal actions and final state; independently replay all
rendered sentences through established checker, for each object's labels. Fresh
strings disjoint from prior train/evaluation packs. Intentional same4-event baseline
between order/length. Names, rooms, objects all seen during training. Only8 independent
scenario groups per condition; correlated questions are not independent trials.

Use unchanged exact/semantic scorer, native chat, greedy24 tokens, FP16 MPS and FP32
adapters, batch1. Report answer accuracy, both-field object accuracy, whole-world
accuracy(two-object stage), per-field scores and matched answer consistency. Do not
reuse counterfactual pair-success labels: these paired conditions require the SAME
answers. Descriptive fragility flag per seed if a changed primary condition loses
>=3/16 answers versus its matched baseline. Also flag any whole-world mismatch;
no single small gate establishes universal reliability.

Run order→length→objects sequentially; both seeds complete each stage before next.
One model in memory; source/protocol/data snapshots, output tokens, saved adapter
hash and full-model before/after fingerprints. No weights changed. Caps8GiB driver,
10GiB RSS,512MiB swap growth,15min per stage. No allocator overrides or silent changes.

## Results: all three checks completed serially

Both frozen 160-update adapters were evaluated; weights did not change. Simulator
labels were independently checked against the rendered stories. Scores below are
correct answers, with location and holder asked separately.

| Check | Seed 42 | Seed 43 |
| --- | --- | --- |
| Original order → reordered | 14 → 14 /16 | 16 → 15 /16 |
| 4 → 8 → 16 events | 14 → 13 → 11 /16 | 16 → 14 → 15 /16 |
| Single-active, primary object | 8/16 | 12/16 |
| Two grouped, primary object | 8/16 | 10/16 |
| Two interleaved, primary object | 9/16 | 12/16 |
| Single-active, both objects | 10/32 | 13/32 |
| Two grouped, both objects | 18/32 | 22/32 |
| Two interleaved, both objects | 16/32 | 22/32 |
| Interleaved stories with all four answers correct | 0/8 | 1/8 |

Order totals hide changed errors: seed42 lost two correct answers and fixed two;
seed43 lost one. Four-event outputs replayed exactly across the first two stages.
Seed42's 16-event score crosses the predeclared three-answer net-drop flag; seed43
is neither uniformly worse nor monotonically worse with length. No object-stage
primary net drop crosses that flag, but absolute accuracy and whole-world errors
clearly preclude a reliability claim. Interleaving is not consistently worse.

A posthoc coverage audit found that all 64 training stories in BOTH original and
revised packs query the first-listed object. Secondary-only scores are 2,10,7 /16
for seed42 and 1,12,10 /16 for seed43 (single/grouped/interleaved). This is a concrete
coverage gap, not proof of one causal shortcut. Primary-object failures already
show a separate composition weakness. The single-active control is weak too;
therefore these results cannot attribute all failures to tracking two active objects.
Each condition contains only eight scenario groups; answers within a group correlate.
Earlier 61/64 and 62/64 confirmation scores remain valid on their narrower set.

All 352 generated answers used the unchanged scorer and checked labels. All three
runs completed within caps; maximum sampled driver memory 4.299 GiB, no swap growth.
Full-model fingerprints match before/after each seed. No training or broad-story
retention rerun; parent, adapters, earlier evidence and original final test preserved.

Evidence: [order decision](records/smollm2-stress-order-decision.json),
[length decision](records/smollm2-stress-length-decision.json),
[objects decision](records/smollm2-stress-objects-decision.json),
[coverage/resources audit](records/smollm2-stress-coverage-audit.json).
Raw outputs and token IDs: [order](records/smollm2-stress-order.json),
[length](records/smollm2-stress-length.json), [objects](records/smollm2-stress-objects.json).
Readable samples: [order](SMOLLM2_STRESS_ORDER_SAMPLES.md),
[length](SMOLLM2_STRESS_LENGTH_SAMPLES.md), [objects](SMOLLM2_STRESS_OBJECTS_SAMPLES.md).
Frozen pack: [data](records/smollm2-stress-data.json). Run IDs and resource measurements
are in the audit; each run retains its original protocol/source/data snapshots.

## Next proposed training experiment

Test balanced query roles first: keep the existing training stories and architecture,
label both objects using the simulator, and compare first-only versus balanced-object
question sampling under matched updates and seeds. Preserve original candidates.
Freeze fresh story-group-held-out evaluation before training, score each object slot
and both fields, and check familiar tracking and broader-story retention. Record
exposure differences. Existing stress cases are now development diagnostics, not a
fresh confirmation set. Only change event composition in a separate later experiment
if this fails to address the primary-object weakness. No new training is queued.
