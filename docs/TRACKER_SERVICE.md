# Local controlled-language tracker

This tool combines the frozen Qwen3-1.7B extraction adapter with a deterministic
world simulator and a rejection-only sentence validator. Model weights are not
changed by running it. It supports up to100sentences and8entities per role, but
those are input limits, not a guarantee of successful model extraction.

Use exactly these forms, with declared names copied literally:

- `Maya moves to the garden.`
- `The key is in the garden.`
- `Maya picks up the key.`
- `Maya drops the key.`

Unknown words outside these sentence forms, negation, transfers and pronouns are
unsupported. Names must be distinct even ignoring case; reserved unknown/none/null
names, duplicate JSON fields and hidden gold-answer fields are rejected.

See [example input](../examples/tracker/drop-and-move.json). Required fields:
people, rooms, objects, sentences. Optional queries is a list of objects with kind
`location` or `holder` and a declared entity. Holder queries require an object.
Without queries, the tool reports every person's location and every object's
location and holder. An optional legacy question_object is checked but does not
change the default report. It never asks the model to write a final explanation.

## Run

From the project directory, check input without loading the model:

```sh
.venv/bin/python scripts/track_story.py examples/tracker/drop-and-move.json --check
```

Run with the verified runtime and a new journal/output path:

```sh
TOKENIZERS_PARALLELISM=false uv run --no-project --python 3.10 \
  --with mlx-lm==0.28.3 --with mlx==0.29.3 --with transformers==4.51.3 \
  python scripts/track_story.py examples/tracker/drop-and-move.json \
  --journal runs/my-tracker/journal.json --output runs/my-tracker/first.json
```

To pause intentionally, add `--pause-after 3`. To resume, use the same task, journal
and seed, omit pause-after, and choose a new output path. Completed replay loads no
model. A changed task/model/core implementation or corrupted prefix is refused.
Rejected attempts are terminal: the tool does not automatically retry or silently
correct them. An interrupted in-flight generation may need to be generated again;
already committed events are replayed and validated without calling the model.
Recorded token usage carries across resumes. Uncommitted work lost in a process
crash cannot be reconstructed from the journal.

Exit0means completed or intentionally paused; inspect status. Exit2means the model
or world rules rejected the attempted story. Exit1means an input, identity, resource
or other execution error. Partial runs include a prefix snapshot but **no final
answers**. A guard rejection prevents incorrect state updates; it is not success.

## Answers and limits

For a dropped object, holder is null with status unheld. An unmentioned object's
holder is null with status unknown, and its location is unknown. Evidence lists
supporting event history and original sentence numbers; it is not a minimal proof
or model-generated reasoning trace. Location/holder answers are computed by the
simulator from validated model events.

Only one process may write a journal. Writes use atomic replacement; checksums
catch accidental corruption, not an attacker able to rewrite local files. Keep
journals, output files and adapter artifacts backed up separately if needed; runs
and data are ignored by Git. Nothing is uploaded or downloaded by this CLI.

Native thinking stays enabled with4096tokens/response,40960recorded generated tokens
per story and8192context tokens. One GPU process,11GiBMLX,8GiBRSS,128MiBnew swap,
20minutes per process. There is no automatic model retry, training or weight merge.

Consult [expansion results](TRACKER_EXPANSION_RESULTS.md) for the measured limits.
The fresh acceptance suite exposed incomplete copying of `front den` as `den`;
expanded extraction reliability is not established. The guard rejects this output.
