# Miniature-world learning track

Start with [Lesson 1: state and rules](01_state_and_rules.ipynb). Predict each result before running its cell. The notebook includes actual executed outputs and an exercise.

The simulator in [mini_world.py](mini_world.py) uses standard Python only. From the repository root:

```sh
uv run --frozen python -m lessons.mini_world
uv run --frozen python -m unittest discover -s tests -p 'test_mini_world.py' -v
```

`World` stores people, rooms, objects, and their relationships. `Event` describes one change. `apply` checks the preconditions before changing state. `location` answers a question using current state; `snapshot` preserves a copy for inspection.

The first lesson covers dictionaries, dataclasses, state transitions, indirection, invariants, exceptions, and regression tests. All observations are visible; this is not a model of different characters' private knowledge. `unknown` means the observation sequence never established the location. People can carry multiple objects; capacity, time, hidden actions, and free-form language parsing are outside these rules.

The saved [example trace](../docs/records/mini-world-example.json) is simulator ground truth, not model output. The simulator remains separate from the trained model.

The [v1 dataset and evaluation protocol](../docs/MINI_WORLD_EVALUATION.md) are now
implemented. Inspect the development previews before defining specialist training.
The [first specialist run](../docs/MINI_WORLD_TRAINING.md) reached 55.5% development
accuracy but failed the reliability target, especially on long stories. Next we
will diagnose those failures. Teacher generation and automated experiment
selection remain later steps.

Session continuity: [current stopping point and next task](../docs/RESUME.md).
