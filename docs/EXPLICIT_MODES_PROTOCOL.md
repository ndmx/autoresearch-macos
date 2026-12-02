# Explicit modes v1 — frozen comparison

September 29, 2026. User approved explicit ordinary/tool modes after autonomous
routing failed. No training, weight merging, automated tuning or default change.

## Interface and hypothesis

Caller supplies mode=ordinary or mode=tool plus tool=calculator/history. This is
explicit user input, not a learned routing decision. Ordinary requests use the
original adapter with its normal user prompt. Tool requests use the trained
adapter and existing tool prompt; the host requires the selected tool, validates
arguments and renders its actual value. One generation, at most one tool call.
No model paraphrase, fallback solver or inferred routing label. Host checks can
ask for required structured fields missing from a proposed call. They cannot
recognize every fully formed but invented argument or ambiguous natural-language
request. Schema validation does not establish semantic correctness.

Hypothesis: caller choice removes the failed router while exact rendering avoids
some result-reading mistakes. Before/after semantics and missing information may
remain weak. Hold both adapter files fixed, one shared base, verified switching,
native thinking, seed42,temperature0.6,top-p0.95/top-k20,4096response tokens,
8192context and12288total. Existing native loops retain up to2calls/3generations;
explicit mode uses1generation/1call. Record costs and information differences.

## Fresh comparison

Three serial arms on40fresh requests: existing original tool loop, existing
trained tool loop, explicit modes.8arithmetic,16history,8direct copying,8ambiguous
requests. Caller choices are serialized with the explicit requests. Ambiguous
history requests have a bound journal and declared names; the omitted referent
or time must still be identified. No ambiguity labels or expected argument values
are supplied to the host/model. Original arms receive identical questions and
visible contexts but no caller mode/tool hint; this measures a user-assisted
system, not an equal-information claim about model intelligence.

History fixtures use paired legal simulator journals (same visible context,
different hidden facts),new names/numbers/prompts. No learned story ingestion.
No questions overlap earlier training/evaluation tasks. Independently derive all
history labels from World state/pickup sequence and compare with actual tool
responses before GPU runs. In particular held means return the person value;
unheld and unknown stay distinct. Freeze/hash data and sources.

Report total,complete-request and ambiguity accuracy,exact first calls,unnecessary
calls,host-generated clarification counts,latency/tokens. Judge clarification
field plus question; manually inspect scored successes. Reuse64extraction and
6objective/2prose preservation prompts. Explicit legacy endpoints use original
adapter directly; this is endpoint preservation,not autonomous routing evidence.

Acceptance:>=36/40total,>=30/32complete,>=6/8ambiguity,>=2net gains over stronger
individual arm (if stronger>=39 require non-regression and report ceiling),no loss
of original preservation successes or material prose degradation. No further
candidate or prompt repair based on heldouts. Failures remain visible; mode stays
opt-in even if narrow pilot passes. No original final/confirmation suite access.

## Bounds

One GPU process/base at a time; two small cached adapter sets.11GiBMLX live+cache
or peak,8GiBRSS,128MiBnew system swap;<=1200seconds per arm. Stop on resource
failure. No updates to weights. Preserve completed snapshots and source data.
