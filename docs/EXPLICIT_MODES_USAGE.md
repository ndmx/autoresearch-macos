# Explicit ordinary and tool modes

Choose the mode yourself. The original adapter answers ordinary prompts; the
trained adapter proposes tool calls. There is no model router, weight training,
or automatic change to existing defaults.

From the repository root, use the pinned runtime:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
  --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
  python scripts/use_explicit_modes.py --mode ordinary 'Repeat exactly: blue sky'
```

For a calculator request:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
  --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
  python scripts/use_explicit_modes.py --mode tool --tool calculator 'What is 431 plus 57?'
```

For history, choose `--mode tool --tool history` and provide both `--task PATH`
and `--journal PATH`, plus a question about a declared entity. The host validates
the journal before loading the model. The model sees only declared names and
committed step count. A tool request must propose the selected tool; direct guessed
answers and different tools are rejected. No automatic retry or fallback.

`result.source` distinguishes original answers, model clarification, host schema
clarification and host-rendered tool values. Missing required fields in the model's
proposal cause a clarification without executing a tool. A fully formed wrong
argument can still pass validation; this interface cannot detect every ambiguous
phrase or before/after error. Inspect proposed arguments and the returned trace.

Held objects return the holder's name. Known loose objects return `unheld`;
unobserved facts return `unknown`. Exact rendering preserves what the tool says,
but the tool may have been asked the wrong question. Selecting the appropriate
mode/tool is the caller's responsibility; this is not autonomous model routing.

The JSON API is `explicit_modes.run_explicit(request, context, original,
specialist, tools)`, with `request` either `{"mode":"ordinary","prompt":"..."}`
or `{"mode":"tool","tool":"history","prompt":"..."}`. Callback functions take
chat messages; the runtime handles adapter selection. One generation per request,
at most one tool execution. One base model, two small adapter sets, original
memory caps. No new training or merged weights.

[Protocol](EXPLICIT_MODES_PROTOCOL.md) defines the completed comparison procedure.
Historical commands use `explicit_modes_data.py`, then `run_explicit_modes.py`
with `--arm baseline`, `--arm trained`, `--arm explicit` serially. Existing data
and result records cannot be overwritten. `audit_explicit_modes.py` audits saved
artifacts without GPU; `report_explicit_modes.py` requires the manual prose and
clarification review. Do not launch another candidate without a new decision.
