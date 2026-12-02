# Combined adapters: opt-in use

The original adapter routes or answers; the tool-trained adapter proposes one
calculator/history call; the host renders the tool's exact value. This is a
system-level combination with frozen weights. It is not a merged model or a
trained mixture of experts. The router and tool arguments can still be wrong.

From the repository root:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
  --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
  python scripts/use_combined_tools.py 'What is 231 plus 37?'
```

For history, add `--task PATH --journal PATH`. The host validates that journal and
supplies only declared names and the committed step count to the model. It never
supplies expected answers or an oracle routing label. Inspect `routing`, `trace`,
`source` and `status`: a successfully executed tool may still answer the wrong
question if its arguments were wrong. No automatic retry or answer fallback.

A successful tool answer has source `host_rendered_tool_value`; direct answers or
clarifications have source `original_adapter`. Unknown and known-unheld facts are
rendered separately. Existing extraction/language endpoints still use the original
adapter; the evaluation explicitly labels their preservation checks as legacy
endpoints, not automatic routing tests.

Only one base model is loaded. Two small adapter sets are cached, switched and
verified exactly. Each generation starts with a new prompt cache. Caps remain
11GiB MLX,8GiB RSS,128MiB new swap. No parameter updates take place.

[Protocol](COMBINED_TOOLS_PROTOCOL.md) freezes the comparison. Historical commands:
`scripts/combined_tools_data.py` builds data once; `scripts/run_combined_tools.py
--arm baseline`, `--arm trained`, `--arm combined` run serially with the pinned
runtime above. Existing records prevent overwriting runs. `report_combined_tools.py`
requires the saved manual prose/clarification review; `audit_combined_tools.py`
replays records without GPU. These are not instructions to start another sweep.
