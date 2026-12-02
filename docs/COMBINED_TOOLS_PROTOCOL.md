# Combined adapters v1 — frozen protocol

September 29, 2026. User authorizes a combined system with existing frozen weights.
No training, weight merging, automatic sweep, or default replacement.

## Hypothesis and arms

The original adapter handles routing, direct answers, clarification and the
existing extraction/language endpoints. The tool-trained adapter proposes tool
arguments. The host validates and executes the request, then renders the exact
returned value without model paraphrasing. This should improve tool use without
exposing ordinary endpoints to the rejected adapter. Routing and temporal argument
selection can still fail. Host-rendered answers are system improvements, not new
learned reasoning.

Three arms: unchanged prompt-only baseline; unchanged tool-trained loop; combined
original-adapter router -> tool-adapter call -> deterministic result rendering.
All use the same existing base and adapters, native thinking, seed42, temperature
0.6/top-p0.95/top-k20,4096 response tokens,8192 context,12288 total per task.
Combined router chooses calculator/history, direct answer or clarification; it
receives no reference label or hidden story. Tool stage uses the existing tool
prompt. It must return the routed tool, never an answer fallback. At most one
combined call and two generations; no retries. Original arms retain their existing
maximum two calls/three generations. Record token/time costs as well as accuracy.

## Fresh data and checks

40 fresh cases:8 arithmetic,16 history (8 paired questions on different legal
journals with identical visible entities/counts),8 direct copying,8 clarification.
New names/numbers/prompts; disjoint from prior training/evaluation questions.
History fixtures are gold simulator journals, not learned ingestion. Paired worlds
prevent answers being inferred from fixed fixture layout. Some unknown queries
intentionally remain unknown in both worlds. Names/values are never references
in the runtime arguments. No original reserved final/confirmation suite access.

Run all three arms on identical fresh cases. Report final accuracy, per-category
accuracy, exact first tool/arguments (24 applicable tasks), unnecessary calls,
router decision accuracy separately from argument accuracy, time and tokens.
Semantic equivalence is not assumed by the exact-argument metric. Manually check
successful clarification questions and prose. Reuse64 prior extraction checks
and6 objective/2 prose prompts as preservation probes; combined sends these raw
legacy endpoints to the original adapter explicitly. This checks adapter switching
and preserved endpoints, not the reliability of automatic routing for all prose.

Acceptance:>=36/40 total;>=7/8 arithmetic,direct,clarification and>=14/16 history;
>=2 net correct answers over the stronger individual arm (if stronger>=39,require
non-regression and report ceiling rather than training benefit); no loss of
previously correct original preservation cases. No material prose degradation.
No post-hoc replacement of failures or another candidate. Keep opt-in if gates fail.

## Resource/reproducibility bounds

One base model in memory. Cache only two small adapter tensor sets; switch all
adapter tensors and verify exact equality. No shared KV cache between generations.
No GPU training. Run each arm serially,<=1200 seconds each.11GiB MLX live+cache/peak,
8GiB RSS,128MiB new system swap. Stop on resource failure. Hash datasets/protocol
before inference, snapshot source/data, preserve completed/failed snapshots.
