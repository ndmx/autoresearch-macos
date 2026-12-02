# Two versus four layers: bounded depth experiment

Protocol fixed before training, September 25, 2026.

Training-fit diagnostic on the two-layer contrast checkpoint found only 8/120
(6.7%) both-correct carrier-movement pairs, and 70/120 (58.3%) drop/carry pairs.
Individual accuracy on all 480 paired training stories is 310/480 (64.6%). These
are seen examples, not held-out scores. Thus failure to fit the carrier distinction
exists in training as well as in the unseen 504-pair rule probe.

Hypothesis: more processing layers improve fitting the carrier relation at the
same update count. Change only model depth from two to four in the contrast
configuration. Same width 128, two heads, tokenizer, context, data, initialization
seed, optimizer, batch size, loss, and decoding. Fresh initialization, not a
continuation of the two-layer model. Adding depth also adds value embeddings and
parameters under the existing GPT design; this is a capacity/compute experiment,
not a pure mathematical isolation of depth at fixed parameter count or FLOPs.
The same seed does not imply identical shared-layer weights in different shapes.

Run once for at most 2,000 updates or 300 training seconds; evaluation extra under
existing runner supervision. Report if the time cap prevents matching updates.
No sweep or second seed. Measure unchanged development, identical rule-probe
pairs, and the same 240 training pairs, labelling fit separately from generalization.
Final-test file stays unopened. Model receives story/question only; no lookup tool.

Promising criteria fixed before results:

- Carrier training-pair accuracy >= 26.7% (at least 33/120 pairs).
- Unseen carrier-pair accuracy >= 11.2% (at least 29/252 pairs).
- Overall development accuracy >= 56.75%, no category more than five percentage
  points below the two-layer contrast baseline: familiar >=52%, reserved >=47%,
  long >=15%, unknown >=93%.
- Unseen drop/carry pair accuracy >=38.7% (no regression over five points).

These are exploratory improvement gates, not the stronger reliability target of
80% per tracking category and 90% unknown. If they fail, record the failure without
automatic extra training. One seed cannot distinguish all initialization and
optimization variance, and all probes are now development diagnostics.

## Outcome

Both models completed 2,000 updates and 88,794 supervised tokens. Four layers used
4,980,872 parameters versus 3,539,012 and 164.35 training seconds versus 119.83.
Same data, tokenizer, optimizer settings, seed and update limit; no lookup tool.

| Measure | Two layers | Four layers |
| --- | ---: | ---: |
| Seen carrier pairs: both correct | 8/120 (6.7%) | 25/120 (20.8%) |
| Seen drop/carry pairs: both correct | 70/120 (58.3%) | 96/120 (80.0%) |
| Unseen carrier pairs: both correct | 3/252 (1.2%) | 3/252 (1.2%) |
| Unseen drop/carry pairs: both correct | 110/252 (43.7%) | 97/252 (38.5%) |
| Development overall | 56.75% | 54.75% |
| Familiar | 57% | 48% |
| Reserved pickup pair | 52% | 56% |
| Long | 20% | 17% |
| Unknown | 98% | 98% |

The deeper model improved training fit but failed every predeclared promising
gate and the original reliability target. More depth in this run did not improve
unseen tracking. Training fit itself remains weak for carrier movement. Do not
infer that all deeper architectures fail or that this proves a specific mechanism.

Training `mini-world-train-20260925T095245Z-13eb73`; fit
`mini-world-fit-20260925T095558Z-4ce482`; probe
`mini-world-rules-20260925T095605Z-ce4d23`. All 480 training-pair examples and
1,008 probe inputs/labels/IDs matched the two-layer comparison exactly. Source,
input, checkpoint and output hashes verified; development independently rescored;
strict checkpoint reload reproduced 16 predictions. All 59 tests passed. Zero
live GPU tensors at completion; driver allocation 4,080,615,424 bytes (~3.80 GiB).
Final test unchanged/unopened; completed prior runs preserved.

[Two-layer training fit](records/mini-world-contrast-training-fit.json) and
[full four-layer results and acceptance checks](records/mini-world-depth4.json).

Next proposal: a small curriculum isolating carrier identity and movement before
adding drops or distractors. Require both training fit and held-out-name/order
performance before increasing complexity. Define held-out conditions before
training and avoid fitting these existing probe examples. No further run is queued.
The tool-assisted cross-checking interface is deferred until after learning work,
as requested by the user; simulator labels remain offline evaluation ground truth.
