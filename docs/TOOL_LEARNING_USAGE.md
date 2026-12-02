# Model-chosen tools

This opt-in runtime asks the model to choose calculator/history calls, consumes
the real tool results, and returns its answer or clarification. Unlike the event
tracker, it does not choose calls on the model's behalf. The strict host permits
two tool calls, rejects unknown fields/tools, and never executes arbitrary code.
Model answers can still be wrong; inspect `trace` and the experiment results.

From the repository root, calculator or clarification:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
  --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
  python scripts/use_tool_learning.py 'What is 113 plus 17?'
```

Bind your existing task and validated journal with `--task PATH --journal PATH`.
Ask about a declared entity and optionally an event step. The model receives only
the declared names and committed step count; the tool reads the validated journal.
It cannot choose another journal path. Unknown facts and known unheld objects
have different values (`unknown` versus `unheld`). Model result JSON includes the
calls, actual tool results, final response, identity, tokens and memory readings.

`--arm baseline` is the default. `--arm trained` loads the separate tool-training
adapter and is experimental; read the results before relying on it. Neither
option changes the existing tracking CLI or accepted adapter. Calculator/history
are read-only. No internet, shell, arbitrary file, or write tools are exposed.

## Reproducible experiment

[Protocol](TOOL_LEARNING_PROTOCOL.md) freezes the datasets, training settings,
comparison, resource caps and adoption conditions. Commands below are historical
run instructions, not permission to launch another candidate. Existing records
prevent overwriting completed runs.

1. `.venv/bin/python scripts/tool_learning_data.py` generates checked data once.
2. With the pinned runtime above, run `scripts/train_tool_learning.py --phase smoke`,
   then `--phase pilot` only after a successful smoke. Both start from the parent.
3. Run `scripts/run_tool_learning.py --arm baseline`, then `--arm trained` serially.
4. Read raw outputs, preservation stories, and paired metrics before adoption.

The dataset and all journal fixtures are hashed. Training snapshots and evaluation
snapshots are under `runs/tool-learning-*`. They and model weights are ignored by
Git and need separate backup. The simulator-built history fixtures test tool use;
they are not evidence of a model reading those stories correctly.
