# Explicit writer system instructions

Frozen September27,2026. User asked to implement clear, consistent system instructions and measure effects. Runtime prompts are centralized and versioned in `scripts/writer_prompts.py`. Legacy wording preserved; explicit candidate requires short continuation, same actors/state/quantities, missing-resource prerequisites, listed actions once and in order, no added people/dialogue/actions. This is inference prompting only,not training or a guarantee.

Compare legacy versus explicit SYSTEM message on the same16 already-inspected tracker-writer cases. Both get byte-identical guided USER messages, same latest paired2400 adapter,native chat,FP32,greedy96 tokens.32 generations,all reviewed before completion. Reused cases are a development/regression comparison,not fresh generalization evidence. No case answers or grammar expansions inserted into prompt. Guard unchanged; fallback outputs not counted as model success.

Adopt explicit as the tracked-writer default only if raw state correctness improves by>=2/16,readable count does not decrease,and verified-plan compliance does not decrease. Review state correctness/readability under previous rubric; additionally plan compliance requires all listed actions once,in order,no extra actions. Require legacy outputs exactly reproduce previous guided completions before comparing. Otherwise retain legacy default and expose explicit as an opt-in. Generic ask_small_sft retains its old default/checkpoint because it is a different checkpoint.

Same4GiB driver/6GiB RSS/128MiB swap-growth caps,15min deadline,no retries. Snapshot prompt source and its digest,exact messages,weights and outputs. Single unblinded Codex review,not independent. Old snapshots/training packs/default model selection remain unchanged.

## Result: implementation complete; concise default retained

All32 generations reviewed. Legacy arm reproduced previous guided completions exactly;
USER messages byte-identical between arms. SYSTEM message was the only prompt change.
Model weights unchanged. Comparison runtime65.1s,peak sampled driver
1.707GiB. No training,downloads or new checkpoints.

| Measure /16 | Concise legacy | Explicit candidate |
|---|---:|---:|
| State-compatible raw output |10|2|
| Readable raw output |11|3|
| Verified plan compliance |5|1|
| Guard acceptance |0|0|

Explicit prompt failed adoption gates. It caused malformed action/JSON fragments,
wrong locations/ownership and invented remaining quantities. This small reused-case
comparison supports retaining the concise prompt for this checkpoint; it does not
establish that detailed system prompts are generally harmful. Single unblinded review,
with baseline state/readability ratings reused after exact equality checks.

Implementation: `scripts/writer_prompts.py` centralizes both prompt versions;
`scripts/write_tracked_story.py` is a model-backed tracked-writer CLI with native chat,
verified local weights,FP32,version selection and attributed checked fallback.
`docs/records/writer-prompt-policy.json` keeps legacy as measured default.
`ask_small_sft.py` shares the module and accepts `--story-prompt explicit` as opt-in;
its older checkpoint/default remain unchanged and were not tested by this comparison.
Historical training packs and completed evaluator snapshots remain unchanged.

Actual CLI generation reproduced the matching legacy evaluation output and delivery.
The deterministic fallback remains conservative; centralizing prompts did not fix it.
No further prompt sweep,training or promotion queued.

Run the tracked writer in the pinned environment:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 python scripts/write_tracked_story.py examples/tracker-writer-case.json
```

Use `--prompt-version explicit` only to explore the rejected candidate. Output includes
raw draft,prompt version,state,plan,and whether delivery came from model or fallback.

[Decision](records/writer-prompt-decision.json),[review](records/writer-prompt-review.json),
[samples](WRITER_SYSTEM_PROMPT_SAMPLES.md),[CLI verification](records/writer-prompt-cli-check.json).
