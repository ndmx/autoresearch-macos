# Carrier training-order variation

Protocol declared September 25, 2026, before either run.

Hypothesis: two valid training setup orders reduce reliance on fixed fact positions
and improve generalization to the still-unseen place/carrier/other order. User
prediction: "Help one seed more than the other."

Retain all 336 original training stories and add 336 counterparts that reorder
the first three events from carrier/place/other to other/carrier/place. Pickup
and final move are unchanged; labels are replayed with the simulator. The result
is 672 training stories / 336 matched pairs with equally frequent room answers.
Keep the 672 development stories byte-identical. All reserved carrier/other roles,
the place/carrier/other order, and original reserved pickup pairs stay excluded
from training. No final-test reads, extra events, drops, or new objects.

Run exactly two fresh comparisons, seeds 42 and 43, sequentially: 5,000 updates /
300 training seconds each, plus supervisor 180 seconds and 30-second stop grace.
Compare each to its same-seed 5,000-update original-data checkpoint. Model,
tokenizer, optimizer, learning rate, batch size, greedy decoding and gates are
unchanged. Same updates means roughly equal example presentations but fewer
repetitions per unique story after doubling training diversity; this is not an
epoch-matched comparison. No extra epochs or adaptive run selection.

Gate per seed: >=95% both-correct training pairs (320/336); each dev group must
have >=95% individual accuracy AND >=90% both-correct pairs. Call the change
robust across these two tested seeds only if BOTH pass all original gates; otherwise
report every gain/regression and remain at stage 1. Measure training fit overall
and separately by setup order. Verify deterministic generation, simulator labels,
pair consistency, no exact story overlap, all snapshot hashes and strict reload.
These remain development checks, two correlated-template seed trials, not a final
test or proof of general tracking. No tools are supplied to the neural model.

## Results

Both planned runs completed 5,000 updates: seed 42 in 187.54 training seconds,
seed 43 in 186.88. Dataset, source and evaluation integrity checks passed.

The following figures require both answers in a matched pair to be correct:

| Group | Seed 42 original | Seed 42 varied order | Seed 43 original | Seed 43 varied order |
| --- | ---: | ---: | ---: | ---: |
| Training | 168/168 (100%) | 336/336 (100%) | 168/168 (100%) | 297/336 (88.4%) |
| Unseen roles | 64/84 (76.2%) | 80/84 (95.2%) | 81/84 (96.4%) | 84/84 (100%) |
| Unseen order | 137/168 (81.5%) | 165/168 (98.2%) | 136/168 (81.0%) | 142/168 (84.5%) |
| Both unseen | 69/84 (82.1%) | 69/84 (82.1%) | 73/84 (86.9%) | 81/84 (96.4%) |
| All unseen | 270/336 (80.4%) | 314/336 (93.5%) | 290/336 (86.3%) | 307/336 (91.4%) |

Individual accuracy for varied order, seed 42 / 43: training 100% / 94.2%;
roles 97.6% / 100%; order 99.1% / 92.3%; joint 88.7% / 98.2%; overall unseen
96.1% / 95.7%. Overall averages do not replace the per-group gate.

Seed 42 PASSED training, role and order gates, but FAILED joint. Seed 43 PASSED
role and joint gates, but FAILED training and order. Neither passes stage 1;
do not combine the strongest categories from separate models into a claimed pass.
The user predicted one seed would benefit more: on the order-only test, seed 42
improved 16.7 percentage points, seed 43 3.6 points. Both improved overall, but
the benefits differ by group. Seed 42 joint individual accuracy actually fell
from 91.1% to 88.7% despite unchanged both-correct pair count.

Training fit by order: seed 42 is perfect for both. Seed 43 is 149/168 pairs
(88.7%) for original order and 148/168 (88.1%) for the added order. Its 39 wrong
training answers span both orders. It has not fully fitted the enlarged training
set at this budget; this is distinct from seed 42's generalization failure.

New immutable snapshots:

- Seed 42: `mini-world-train-20260925T104517Z-439cd7`, fit
  `mini-world-fit-20260925T104843Z-a0c306`.
- Seed 43: `mini-world-train-20260925T104852Z-5d4bf6`, fit
  `mini-world-fit-20260925T105222Z-e9a4ba`.

All 64 tests pass. Both generated splits reproduce exactly; dev bytes match the
original. Simulator replay, reserved role/order exclusions, unique story IDs,
matched pairs and balanced labels checked. Builder, data, training source,
snapshot inputs, checkpoint/result and fit-example hashes verified. Dev and
training-fit predictions independently rescored; strict reload matched 16
predictions per run. End MPS memory: zero live tensors / 365,264,896 driver bytes
in each run (~348 MiB, not a peak). Original final test untouched. No commits,
pushes, extra runs, drops or distractor padding.

[Dataset manifest](records/carrier-orders-manifest.json) and
[all results, role breakdowns and errors](records/carrier-orders-result.json).

Next proposed check: predeclare fresh 10,000-update runs on this larger dataset
at seeds 42 and 43, keeping everything else fixed (600-second training cap each).
Doubling updates would approximately match the repetitions per unique story of
the original 336-story / 5,000-update runs. Compare to these fixed-update results
and retain every gate. This would test whether insufficient repetition explains
seed 43's training-fit gap; it may not fix seed 42's joint generalization failure.
This follow-up is proposed only; no further run is queued.
