# Independent tracker tools

These additions are independent. The original `track_story.py`, its default
adapter and old journals are unchanged. Both model variants are explicit
experiments. The copy checkpoint regressed on arithmetic,sorting and prose and
must not replace the original model. Constrained decoding did not improve semantic
accuracy on the frozen comparison. Consult [results](INDEPENDENT_TRACKER_RESULTS.md) before adopting one.

## Constrained decoding or copying adapter

From the project directory:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
  --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
  python scripts/track_variant.py examples/tracker/drop-and-move.json \
  --arm constrained --journal runs/constrained-demo/journal.json \
  --output runs/constrained-demo/result.json
```

`--arm constrained` uses unchanged accepted weights and restricts final JSON to
role-valid events containing complete declared names. Thinking remains unrestricted.
The mask never sees the sentence meaning or correct event. It can choose a valid
but wrong person/room; sentence validation still rejects such errors.

`--arm copy` uses the separately fine-tuned copying adapter with ordinary decoding.
Use a different journal/output path. `--arm baseline` uses the original accepted
adapter with ordinary decoding. There is no combined constraint+copy arm. Journals
bind the selected arm,weights,seed and core implementation; do not mix them.

`--check` validates input without loading a model. `--pause-after N` and resume
behavior follow [the existing service guide](TRACKER_SERVICE.md). The same memory,
response and story budgets apply. Output paths must be new. No training happens
when using these commands. Original reserved evaluations remain unused.

## Historical queries without inference

Use the task JSON and its matching journal:

```sh
.venv/bin/python scripts/query_history.py examples/tracker/drop-and-move.json \
  --journal runs/constrained-demo/journal.json \
  --query '{"kind":"location","entity":"key","at_step":4}'
```

Queries are typed JSON, not arbitrary natural-language questions:

- `location`: a person's or object's room after `at_step`.
- `holder`: an object's carrier after `at_step`,or known-unheld versus unknown.
- `before_step`: use instead of at_step for the state immediately before an event.
- `previous_holder`: requires `entity` and `before_person`;returns the previous
  **distinct known holder** before that person's latest observed pickup,as of the
  requested step. It does not infer unobserved ownership.

Example: `{"kind":"previous_holder","entity":"key","before_person":"Maya"}`.
Event0is the initial unknown world. Omitting time means the committed prefix end.
Queries beyond that prefix are refused. Failed or paused stories can still support
historical answers for their validated prefix,with `full_story_complete:false`.
A complete journal queried at an earlier step still reports the journal's complete
status separately from the requested `at_step`.

The tool verifies task binding,checksum,each saved model JSON event,its sentence
meaning and world legality before answering. It returns evidence step numbers and
sentences. No model is loaded;no journal or weights are modified. Checksums detect
corruption,not an attacker able to rewrite files;semantic replay remains mandatory.

For a host-managed model tool,bind `HistoryTool(task,journal)` and dispatch:
`{"tool":"history","arguments":{"kind":"holder","entity":"key","at_step":4}}`.
The model cannot choose a file path through its arguments. This exposes a callable
tool;it does not claim the model has learned when or how to select historical queries.
