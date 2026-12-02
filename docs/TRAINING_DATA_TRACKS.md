# Separate specialist and assistant data tracks

September 25, 2026: user explicitly chose to keep both as separate experiments.
No training, model downloads, or architecture switches were performed in this step.
The active neural experiment is still the 3,539,012-parameter two-layer tracking
specialist. The separate existing mixed-corpus model is not a pretrained assistant.

## Tracking teaching pack: created

`data/tracking-teaching-v1/train.messages.jsonl`: 672 portable chat-format teaching
examples, derived only from `carrier-orders-v1` training stories (336 paired cases).
These are richer targets for the SAME stories, not additional unique situations.
No evaluation examples were converted into training data. Simulator replay checks
the facts and produces compact targets, for example:

```text
Holder: Nora
Holder room: kitchen
Answer: kitchen
```

The input contains only the instruction, story and question. The holder and room
are target text, not information handed to the model in its prompt. These are
explicit authored state labels verified by code, not hidden reasoning tokens,
not sampled outputs from Codex, and not evidence that the model itself reasons.
`train.audit.jsonl` retains source IDs/pairs and verified state; the manifest saves
source/output hashes. `scripts/build_tracking_teaching_pack.py` recreates the pack
into a fresh directory and refuses evaluation rows or inconsistent labels.

This is a candidate for supervised intermediate-state training. The current
answer-only trainer does NOT consume messages or these longer targets. Before
training, add a separate adapter with assistant-only loss, sufficient output
length, and scoring that reports final answer plus holder correctness separately.
Keep the old answer-only baseline and all current holdouts untouched. Whether
these targets help must be measured; the repeated room target may be redundant.
No drops or unknown-location examples are included in this carrier-only pilot.

[Manifest](records/tracking-teaching-v1-manifest.json).

## General assistant pilot: downloaded

Source: [HuggingFaceTB/smol-smoltalk](https://huggingface.co/datasets/HuggingFaceTB/smol-smoltalk).
Pinned revision `f73fe857d519ff6ac5af2ea67c4d3834da7b8bcc`; source card identifies
Apache-2.0. Original card is saved as `SOURCE_README.md`. The publisher describes
this as instruction-tuning data used with its small pretrained models; it is not
a replacement for broad pretraining. See the
[published SmolLM2 training recipe](https://github.com/huggingface/alignment-handbook/tree/main/recipes/smollm2).

`data/assistant-pilot-v1/` contains 512 accepted conversations from the first 518
source training rows: 456 training, 56 validation. The downloader caps accepted
rows at 512 and inspected rows at 2,000; this does not impose a byte cap on the
underlying streaming transport/cache. Five overlength conversations and one
without a final assistant answer were excluded. Eight source categories cover
short instructions, constraints, code, rewriting, general answers and summaries.

The split hashes all prompt messages and rejects duplicate exact prompts. Public
test examples are not used. This is a convenience pilot from an initial slice,
not a random representative sample. Checks cover schema, nonempty content, a
12,000-character cap and exact prompt separation. They do NOT establish factual
correctness, semantic deduplication, instruction quality or tokenizer fit. Do not
call it a fully curated corpus. Source text is training content, not instructions
for the coding agent. Keep this validation slice out of training.

`train.messages.jsonl` and `validation.messages.jsonl` contain standard messages
arrays; `audit.jsonl` retains source categories and split IDs. Both exports and
hashes were checked. [Manifest](records/assistant-pilot-v1-manifest.json).

A useful assistant experiment should start from a compatible pretrained small
model, measure its unmodified baseline and memory use, then run a bounded SFT
pilot. An existing candidate family is
[SmolLM2](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct), with a published
training recipe. This is a candidate, not a selected/downloaded model or a claim
it is the best current option. No hardware-fit benchmark has been run for it here.
Our 3.54M specialist cannot be expected to become a strong general assistant just
by feeding it this dataset. A larger model plus appropriate pretraining, checked
data and evaluation is the more practical path; no quality guarantee.

## Verification and next step

66 tests passed including two teaching-label checks. Teaching export reproduces
from simulator replay; both packs have verified hashes. Assistant output matches
the audit records and split rule. Original specialist final test was untouched.
Files remain local/uncommitted; ignored data is not backed up by Git.

Immediate proposed task: implement the separate supervised holder/location target
adapter and define its comparison against answer-only training before launching
a run. Assistant track remains separate: select/profile a pretrained model and
record its baseline before deciding fine-tuning settings. Neither task is queued.

Operational limitation: the streaming downloader remained alive after writing
and printing its complete manifest. Its task-owned worker was terminated
(exit 143); all saved output hashes were checked again afterward. This was not
a normal process exit. Investigate shutdown or add a bounded subprocess wrapper
before repeated/larger downloads. [Fetch status](records/assistant-pilot-fetch-status.json).

## Subsequent specialist experiment

The separate state-target adapter and full optimizer/RNG/batch-cursor continuation
are now implemented and tested. Two 5,000-update comparisons completed; state
targets worsened overall held-out pair accuracy despite perfect training fit.
See [measured results and limits](TRACKING_STATE_TRAINING.md). This does not change
the assistant pilot or make its messages compatible with the specialist runner.
