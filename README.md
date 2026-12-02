# AutoResearch

A local research loop for training and improving a small language model on Apple Silicon.

The working baseline uses a reconstructed 92 MB corpus, an 8,192-token tokenizer, and a 19.66-million-parameter model. Its latest five-minute baseline achieved validation BPB **1.48953** with seed 42 and 65,536 evaluation tokens.

Paired-seed testing retained the default matrix learning rate of `0.025`: lowering it to `0.020` helped some seeds but was worse on average. See the [comparison record](docs/records/paired-seed-comparison.json).

A combined code/math/conversation/Bible experiment is available through `experiments/mixed-v2.json`. It preserves source records and uses explicit token proportions; the original baseline remains available.

For a hands-on introduction to the computer science behind this work, start with [the miniature-world lesson](lessons/README.md). It includes a simulator and an executed notebook. The [first specialist training](docs/MINI_WORLD_TRAINING.md) reached 55.5% development accuracy and missed the reliability target.

Returning in a new session? Start with [Resume here](docs/RESUME.md). See [the structure map](docs/STRUCTURE.md) for where each kind of work belongs.

Read the project in this order:

1. [Project chronology](docs/PROJECT.md) — how this fork evolved, what was recovered, and what is verified now.
2. [Operating guide](docs/GUIDE.md) — install, inspect, rebuild, train, and compare experiments.
3. [Research notebook](analysis.ipynb) — chronological evidence, corpus inspection, and analysis of saved runs.

```text
train.py / prepare.py      Model, training loop, data loader, tokenizer
experiment.json           Model, optimizer, seed, budgets, run settings
run_support.py            Configuration validation and atomic saves
program.md                Experiment rules
scripts/                  Recovery, reproducible corpus build, isolated runs
data/reconstructed-v1/    Local text, split membership, tokenizer cache
runs/                     Saved source, configuration, logs, checkpoints
docs/PROJECT.md            Chronological project documentation
docs/GUIDE.md              Current operating instructions
docs/records/             Machine-readable evidence and pinned recipe
tests/                    Regression checks
pyproject.toml / uv.lock   Reproducible environment
```

From this directory, run a new five-minute baseline with:

```sh
uv sync --frozen
uv run --frozen python scripts/run_reconstructed.py
```

This starts a fresh model and saves a new run; it does not resume the previous checkpoint. Live progress, structured metrics, and periodic recovery checkpoints are enabled. See the guide for explicit resume and configuration changes.

The fork's `origin` remains [ndmx/autoresearch-macos](https://github.com/ndmx/autoresearch-macos). The project states an MIT license; dataset licenses and access conditions are separate.
