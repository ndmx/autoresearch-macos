# Optional confirmed1.7B tracked writer

From the project directory, generate with the confirmed adapter:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen \
  --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 \
  python scripts/write_tracked_story.py examples/tracked-plan-location.json \
  --writer plan-1.7b
```

Omit `--writer` to retain the existing360M writer; `--writer small` selects it
explicitly. Larger writer uses verified1.7B base FP16 plus confirmed adapter and
concise legacy prompt. Existing `--prompt-version explicit` remains experimental,
not the confirmed larger-model configuration. Input is a structured case JSON,
not arbitrary natural-language extraction. State/plan are recomputed from events.

Output includes `writer`, `model`, `precision` (base precision), `adapter_sha256`,
`draft`, `state`, `plan`, `delivery`, sampled memory and truncation indicator.
`delivery.source=model` means draft parsed and reached the supported goal;
`delivery.source=deterministic_fallback` means the returned text is the authored
verified renderer. `draft` is always preserved, with `fallback_reason` when rejected.
Never credit a fallback correction to model learning. Guard remains closed grammar;
valid paraphrases can be rejected. No grammar broadening in this integration.

The location example yields `Amira retrieves the locket from the loft.` and source
`model`. To inspect a real model failure and fallback:

```sh
TOKENIZERS_PARALLELISM=false uv run --frozen \
  --with transformers==4.49.0 --with peft==0.14.0 --with accelerate==1.15.0 \
  python scripts/write_tracked_story.py examples/tracked-plan-ownership.json \
  --writer plan-1.7b
```

Model draft: `Amira hands the ukulele back to Amira.` Delivered fallback:
`Amira puts away the ukulele.` Source is explicitly `deterministic_fallback`.
Model and adapter checksums and confirmation decision checked before model loading.
Single model at a time,96 new tokens,greedy decoding; unused cache cleanup/checks every8
tokens. Small cap4GiB driver/6GiB RSS; larger11GiB/8GiB; both128MiB swap-growth guard.
Sampled checks may miss transient peaks. One request per process.

## Verified integration

[Evidence](records/tracked-writer-integration.json). Three live CLI checks: larger
accepted draft,larger rejected draft with fallback,and original default regression.
All exactly match saved evaluation draft and delivery objects.9 guard tests pass;
compilation/help pass. Maximum sampled driver4.377GiB,zero new swap. No training,
weight/default changes,commits or pushes. Prior snapshots preserved. Integration
snapshots and all3 reviewed outputs saved under run identified in evidence record.
