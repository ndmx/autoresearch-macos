# Paired story diagnostic — September 25, 2026

Hypothesis fixed before inference: the first specialist is sensitive to irrelevant
events and/or their distance from the question. Compare the same checkpoint on all
100 familiar and all 100 long development stories in four forms. No new training,
checkpoint selection, or final-test access. User prediction: both prefix and suffix
padding will hurt about equally.

- Original: unchanged events.
- Compact: keep the queried object's place/pickup/drop events and every move by
  anyone who picks it up or drops it; remove other events. This is not guaranteed
  minimal: moves after a drop are retained.
- Prefix: prepend 16 fixed-template moves by a person who does not hold the
  queried object at the end of the original story.
- Suffix: append the same 16 moves by the same person.

Every original and transformed event sequence is replayed through the simulator;
invalid events or changed answers are errors. The same original answer is used
for each comparison. Each original/variant pairing has a stable identifier.
The model receives only story and question. The unchanged 512-token context and
eight-token greedy continuation limit apply; all examples fit (maximum prompt
481 tokens), without truncation. Cache is cleared between variants.

## Results

Each cell is correct answers out of 100 stories.

| Story variant | Familiar | Long |
| --- | ---: | ---: |
| Original | 56 | 14 |
| Compact | 79 | 42 |
| 16 extra events before | 0 | 9 |
| 16 extra events after | 0 | 0 |

All 100 familiar examples became `unknown` under both padding positions, although
all have known answers. On long stories, prefix padding yielded 62 unknowns and
suffix padding yielded 100. User prediction is supported exactly for familiar
stories; the long group shows a descriptive 9-point difference, without a formal
claim of statistical equivalence or significance.

Compacting improved aggregate accuracy but did not help every story. Familiar:
32 incorrect answers became correct, while 9 correct answers became incorrect.
Long: 33 incorrect became correct, while 5 correct became incorrect.

## One traced error

The first saved long-story error concerns Nora and the book. Its 28 original
events include these seven retained by the compact transformation:

1. Nora moves to the hall.
2. The book is in the hall.
3. Nora picks up the book.
4. Nora moves to the kitchen.
5. Nora moves to the hall.
6. Nora drops the book.
7. Nora moves to the garden.

The simulator answers `hall` in every variant. Model output: original `unknown`,
compact `hall`, prefix `unknown`, suffix `unknown`. Prompt lengths are 284, 97,
445, and 445 tokens, respectively. Nora's last movement does not move the dropped
book; this is the same rule the user explained in Lesson 1.

## Interpretation and next experiment

This establishes fragile behavior under these transformations, not a specific
internal mechanism. Length, additional content, event repetition, position, and
training-distribution shift are confounded. Even compact long stories score only
42%, so distraction is not the only demonstrated weakness. Training had only
6–12-event stories; generalization beyond that range was not established.

Next proposed bounded experiment: vary length and distractor position in training,
including both known and unknown targets. Derive all augmented examples from
training records only, preserve reserved pickup-pair exclusions, and replay every
label. Keep development inputs and scoring unchanged. Fix example counts, seed,
update/time budget, and regression limits before training. Do not add development
stories to training or use final test for choosing the change. This experiment is
proposed, not implemented or run in this diagnostic session.

## Evidence and verification

Snapshot: `runs/mini-world-behavior-20260925T093038Z-f25d14`, with a 180-second
supervisor bound plus stop grace. Contains frozen inputs/code/checkpoint,
`examples.json` with all 800 actual predictions, and checksums. All 200 original
predictions matched their saved counterparts. Source/input/output hashes verified.
All 57 tests passed, including legal label-preserving transformations and source
immutability. Original training snapshots were not modified.

[Portable results and worked example](records/mini-world-behavior.json).
