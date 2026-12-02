# Frozen tool comparison v1 protocol

September 28, 2026. Written before model evaluation. User predicts both direct
solvers and checker-driven repairs become reliable. Hypothesis: solver access is
more useful than checker feedback alone. This is a development pilot, not a
reserved final test or evidence of weight learning.

60 fixed fresh tasks (seed928601):20 arithmetic expressions,20 miniature-world
stories with two people/two objects,20 directed six-node route problems. Tracking
uses four event patterns and controlled simulator wording. All route proposals
are valid but nonshortest; some graphs have cycles or tied shortest routes. This
is deliberately narrow, not an internet/general-language benchmark.

Each task is evaluated alone and with tools. The same20 route tasks also run with
checker-only access (140 total model episodes). Tool arms expose calculator,
world_state and route together, so selection is not handed to the model; solver
mode is denied by host policy in the checker arm. No documents, scratchpad,
failure collector, reference events, expected answers or grading feedback reach
the model. World state starts empty for every episode. The model must initialize
entities and translate the story into events itself. All tool arms use the same
frozen interface. The alone arm uses the identical JSON-answer loop with an empty
tool catalog and zero permitted calls. User task text is identical across arms.

Original four-bit Qwen3-1.7B parent, verified hashes, no adapters, thinking disabled,
greedy temperature0/seed42. At most512 tokens per response and2048 per episode,
4096 context including response budget, three calls then final answer. The alone
arm gets one response. These compare deployed workflows, not equal-compute
reasoning methods; token usage and latency must accompany accuracy. No prompt
adjustments, automatic retries, generated-JSON repair or solver fallback.

Arithmetic scoring uses exact Fraction equality with integer/decimal/fraction
strings. Tracking uses stripped case-insensitive room equality. Route scoring
accepts every shortest directed simple path, computed with an independent
exhaustive oracle rather than the tool's BFS. Dataset tests cross-check arithmetic
labels and route labels against tools; tracking expectations are constructed from
known event patterns and checked with the simulator. Missing, malformed and
budget-exhausted answers count as wrong, not dropped. No substring answer search.

Report correct/20 by category/arm, paired fixes/regressions, attempted and successful
relevant-tool selection, invalid call counts, malformed outputs, latency and token
usage. Checker-specific: rejected candidates followed by a correct answer, plus
successful final path checks. A correct unverified guess is not verified repair.
Manually inspect solver/call failures and checker traces. Tool provenance does not
itself prove that arguments correctly represent the task.

Predeclared pilot decision: a category is a useful integration candidate only if
tools achieve at least18/20 correct, improve at least2 cases net over alone, and
regress at most1 previously correct case. Checker repair additionally needs18/20
correct final answers with successful matching final checks. These small-sample
thresholds prioritize practical utility; they do not establish statistical or
broad reliability. If an arm fails, diagnose selection, argument construction and
feedback handling before proposing training. No training automatically follows.

Freeze tasks, source hashes and this protocol before loading the model. Save full
outputs, calls, tool feedback and resource metrics. A response/context budget
failure stops that episode; a memory/wall-time cap stops the whole run. Limits:
one GPU process,11GiB MLX active/cache,8GiB RSS,128MiB new system swap,30minutes.
No resumed run or adaptive recovery. No original final-test or confirmation access.
All prompts are development-quarantined in the run database. Exclude this entire
suite and its story/graph groups from any later training, beyond exact-hash checks.
