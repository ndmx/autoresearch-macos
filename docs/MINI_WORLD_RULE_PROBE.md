# Single-event rule probe — September 25, 2026

Question: does the saved specialist respond correctly when a crucial event changes
which room contains an object? Accuracy alone can hide shortcuts, so the primary
metric is **both stories in a pair correct**. Each pair has different correct
answers and differs in exactly one event, with the same number of events.

## Fixed design

Exhaust all 14 familiar person/object pickup combinations (exclude both reserved
pairs), all three other actors, and all six ordered pairs of distinct rooms.
Construct two families, each 252 pairs / 504 stories:

- Carrier movement: change which person moves to the destination—the carrier or
  another person. Only the carrier's move changes the object's room.
- Drop versus carry: replace an irrelevant move by the other person with the
  carrier dropping the object, before the carrier moves away. Dropped objects
  stay; held objects follow.

Every story ends with the other person moving to a third room, distinct from both
correct answers. A last-mentioned-room shortcut must therefore fail. Each room
is the answer equally often. Stories contain six or seven events, within the
original training event-count range. All legal actions/labels are replayed through
the simulator. Exclude whole pairs if either story/question exactly matches a
training record: zero pairs were excluded. No final-test stories were opened.

This is an exhaustive synthetic diagnostic, not a random independent sample of
language use. Templates and entity permutations are correlated. Above a guessing
expectation does not prove an internal algorithm or rule understanding.

## Results

| Probe | Single-story correct | Both versions correct |
| --- | ---: | ---: |
| Carrier versus other-person movement | 183/504 (36.3%) | 5/252 (2.0%) |
| Drop versus carry | 309/504 (61.3%) | 90/252 (35.7%) |
| Overall | 492/1008 (48.8%) | 95/504 (18.8%) |

Model changed its answer in 58 carrier-movement pairs and 159 drop/carry pairs;
changing the answer is not enough—only 5 and 90 respectively were fully correct.

| Baseline | Single-story accuracy | Both-correct pair accuracy |
| --- | ---: | ---: |
| Always hall | 33.3% | 0% |
| First room mentioned | 50% | 0% |
| Last room mentioned | 0% | 0% |
| Follow carrier's final room, ignore drops | 75% | 50% |
| Independent uniform guessing among three rooms (expected) | 33.3% | 11.1% |
| Uniform guessing two different rooms per pair (expected) | 33.3% | 16.7% |

The random values are mathematical expectations, not measured baselines or
significance claims. Shared templates prevent interpreting 504 pairs as 504
independent demonstrations of reasoning. Actual model decoding was greedy.

## What the evidence supports

Drop/carry pairs show useful input sensitivity beyond constant answers and these
random expectations, but most pairs still fail. Carrier movement performs very
poorly, and a crude carrier-following shortcut beats the model overall. The model
has not demonstrated reliable rules. Neither pure random guessing nor complete
rule learning is established as its mechanism. The first-room shortcut even
slightly exceeds its individual-story score, although that shortcut gets no
complete pair right.

First carrier-error pair: Maya holds the key in the kitchen. Change only
“Leo moves to the garden” to “Maya moves to the garden”; both stories then end
“Leo moves to the hall.” Correct answers are kitchen and garden. The model says
kitchen and hall. It answers one version correctly but does not follow the
necessary change correctly.

## Next work

Prioritize learning who carries the queried object, not merely length augmentation.
Design training-only matched examples that teach the causal effect of carrier
movement and dropping, with variable distractors and balanced room answers.
Keep these diagnostic examples out of training, check exact overlap, and preserve
the original development set and final-test isolation. Fix one intervention and
its evaluation criteria before any new run. This is proposed work, not implemented.

## Verification and artifacts

All 58 tests pass, including paired event differences, simulator validity, label
balance expectations, and pair scoring against known baselines. No training ran.
Snapshot `runs/mini-world-rules-20260925T093518Z-c7ed6d` contains 1,008 actual
predictions plus frozen source/input/checkpoint and verified hashes; supervisor
budget was 180 seconds plus stop grace. Original checkpoints remain unchanged.

[Portable results and selected pairs](records/mini-world-rule-probe.json).
