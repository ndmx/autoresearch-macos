# Miniature-world v1 protocol

This is a synthetic state-tracking task. Labels come from replaying legal events
through `lessons/mini_world.py`, not from a language model. The first training protocol is documented in [answer-only training](MINI_WORLD_TRAINING.md).

## Dataset contract

Seed: `20260925`. Vocabulary: Maya, Leo, Nora, Sam; key, book, coin, cup;
kitchen, garden, hall. Answers are one room name or `unknown`.

| Split/category | Stories | Events per story | Rule |
| --- | ---: | --- | --- |
| Train/familiar | 960 | 6–12 | Exclude both reserved pickup pairs |
| Train/unknown | 240 | 6–12 | Queried object never placed or handled |
| Dev/familiar | 100 | 6–12 | Same generation rules as familiar training |
| Dev/reserved_pair | 100 | 6–12 | Requires Leo picking up key; question asks about key |
| Dev/long | 100 | 24–32 | Exclude both reserved pickup pairs |
| Dev/unknown | 100 | 6–12 | Queried object never placed or handled |
| Test/familiar | 100 | 6–12 | Same generation rules as familiar training |
| Test/reserved_pair | 100 | 6–12 | Requires Maya picking up book; question asks about book |
| Test/long | 100 | 24–32 | Exclude both reserved pickup pairs |
| Test/unknown | 100 | 6–12 | Queried object never placed or handled |

Both reserved pickup pairs are absent from every other category. Names can still
co-occur; the withheld unit is a pickup relationship, not textual co-occurrence.
All known-answer stories begin with a move/place/pickup sequence for the queried
object. Subsequent events are sampled uniformly from enumerated legal actions.
The simulator's existing precondition checks apply to every generated event.

Each story has exactly one question. Its SHA-256 ID hashes canonical event JSON;
an example ID hashes story ID plus question. Exact story duplicates are rejected
across the entire dataset, including within splits. If adding more questions
later, assign their whole story group to one split. Structurally similar stories
and stories equivalent under name substitution are not excluded.

The manifest records seed, sizes, vocabulary, reserved pairs, Python version,
generator/simulator source hashes, split checksums, and answer counts. The builder
refuses to overwrite an existing output directory. Preserve the frozen v1 files;
intentional protocol changes belong in a new version. Reproduction requires the
recorded source and compatible Python runtime. Git does not back up local data.

## Scoring contract

Model input consists only of `story` and `question`, with an instruction to return
one answer. Do not feed answers, events, split/category metadata, or query IDs to
the model. The training adapter constructs input/target boundaries explicitly and shuffles
training records each epoch; source files remain ordered by category.

Predictions use JSONL: `{"id": "example ID", "answer": "kitchen"}`. Exactly one
string prediction per split ID is required. Missing, extra, and duplicate IDs
are errors. Scoring strips surrounding whitespace only, then compares exact,
case-sensitive strings. Explanations, extra punctuation, and wrong case fail.
Report correct/total and accuracy overall and separately per category, alongside
true answer counts. Overall accuracy equally weights the four evaluation
categories because their sizes match; it does not estimate real-world usage.

The majority baseline chooses the most common training answer, resolving ties
alphabetically. Its development result is **102/400 = 25.5%**, always answering
`hall`. Per category: familiar 39%, reserved pair 33%, long 30%, unknown 0%.
See [measured report](records/mini-world-dev-baseline.json).

Use development results for iteration. Freeze model/checkpoint selection,
prompt, decoding, budget, and acceptance criterion before unlocking final test
scoring with `--final-test`. This flag is a procedural guard, not access control.
Final test labels were replay-audited for integrity but no model or baseline test
accuracy has been scored. A revised model after inspecting test results needs a
new untouched test protocol for a fresh claim.

## What this can establish

Successful scores would support fixed-template object tracking under these
rules. Unknown examples have an easy cue: the object is absent from the story.
Reserved-pair dev and test use different pairs and may differ in difficulty.
Long stories also contain more distractors, and random legal actions favor moves.
This is not proof of natural-language understanding, hidden-belief reasoning,
robustness to paraphrases, or usefulness as a general assistant.

Review the [four development previews](records/mini-world-preview.json) before
training. The [training protocol](MINI_WORLD_TRAINING.md) defines the adapter, tokenizer/context
fit, answer-only loss, bounded smoke budget, and numerical success criterion.
