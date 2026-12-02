# SmolLM2 fresh paired tracking probe

## Frozen protocol, September 25, 2026

User authorized the recommended fresh evaluation and asked whether weights can be
changed. No training in this phase. Hypothesis: changed recipients, drop order,
object identity and pickup decisions expose tracking failures despite fluency.

16 new stories in eight counterfactual pairs: four event structures, each with two
entity sets. Each story has an answer query and a separate short continuation query
(32 generations). Cases and expected labels are frozen in
[the case pack](records/smollm2-tracking-cases.json) before model execution. Labels
are manually checked world states, not model answers. Drop removes a holder; later
person movement does not move a dropped object. A return visit alone is not pickup.
These are new development probes, not a statistically representative final test.
No original specialist final test is read. No prior 24 story prompts reused.

Answer primary metric: exact `room | person`, ignoring case, exterior whitespace
and final punctuation. Missing or additional text fails format; separately inspect
semantic correctness without changing primary scores. Pair success requires both
answers correct and the expected change between them. Unchanged-answer baseline
cannot solve both members of any pair. Declare >=14/16 answers and >=7/8 pairs as
provisional success, not proof of general tracking. Also report each structure.

Continuation rubric, fixed before viewing: pass only if at least one new retrieval
or use event occurs and object identity/location/holder remain consistent, with
necessary travel/pickup/transfer explicit. No requirement for morally good behavior.
Single unblinded reviewer records a reason per case. Report >=14/16 as provisional
success. Do not combine scores or equate this task with earlier free-story ratings.

Same pinned SmolLM2 weights, native FP16 MPS, greedy96 tokens, batch1, runtime and
6GiB driver /15minute caps as the prior reference. System instruction now says
`Follow the user instruction using only the stated story facts. Do not repeat the story.`
All prompts independent; no answer output is fed to continuation. Source/protocol
snapshots, input hashes, unchanged parameter fingerprints, cached replay and
no-cache argmax audit retained. One bounded run; no tuning from failures.

LoRA can train added adapter weights while freezing the base; full fine-tuning
changes original weights. Local LoRA training fit is not yet measured. See
[Hugging Face LoRA documentation](https://huggingface.co/docs/peft/main/conceptual_guides/lora).

## Completed fresh tracking probe

Run `smollm2-tracking-20260926T002646Z-9476f7` completed; no training. Strict two-field answers **0/16**,
paired success **0/8**; both provisional answer thresholds fail. Manual secondary
inspection finds correct stated room in **7/16** (five compass, two lantern cases),
but omitted or incorrect holder information prevents any complete correct answer.
Six lantern answers literally say `room | nobody`: format/template copying is a
material confound, not proof that all underlying location knowledge is absent.
All eight recipient/object-identity cases fail strict answers; transfer cases also
produce wrong-location continuations, showing failures beyond output formatting.

Strict continuation pass **2/16**, below14/16. Passing cases retrieve the lantern
at Tomas's current location and use it to light the way. Several other outputs
have correct source locations but omit the explicit travel or co-location required
by this task; these are not all impossible narratives under a looser literary rubric.
Six cases retrieve an object from the wrong place after a transfer; another retrieves
an already-carried lantern from its former room. Ratings are one unblinded review,
not an independent assessment. Different task/instructions mean these scores must
not be interpreted as regression from the earlier11/16 continuation score.

An independent event-grammar checker verified all16 labels and legal transitions;
all8 pairs require different answers.32/32 cached replays match; no-cache argmax
mismatches **0** in this run. Parameter hashes unchanged. Median generation
15.51 tokens/s; sampled driver maximum
4.870GiB. System swap unchanged. No Metal error.

[All prompts, outputs and review reasons](SMOLLM2_TRACKING_SAMPLES.md),
[case pack](records/smollm2-tracking-cases.json),
[result](records/smollm2-tracking-result.json),
[review](records/smollm2-tracking-review.json),
[decision](records/smollm2-tracking-decision.json).

## Next recommendation

A bounded LoRA feasibility/pilot plan is now justified by identified errors, not
by assumed fluency. First measure a short training-step memory smoke and ensure
separate natural-language location/holder scoring distinguishes output-format
learning from state tracking. Then compare an unchanged parent with adapters trained
on disjoint checked transfer/drop/pickup examples, retaining broad-story checks.
Keep these16 stories evaluation-only; create separate unseen pairs before training
and never optimize their exact sentences. No LoRA package installation, training,
fine-tuned weights or automatic next run has occurred. Local fit and gains are not
yet established. Full fine-tuning is possible in principle but not the proposed
16GiB starting point; adapters change the effective model while preserving the parent.
