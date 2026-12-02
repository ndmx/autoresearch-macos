# Tool learning v1 — frozen comparison

September 29, 2026. User authorized prompt-based use plus separate weight training.
Hypothesis: supervised tool trajectories improve action formatting and selection,
but may not improve all decisions or preserve unrelated abilities.

## Design

Both arms use the accepted direct-event Qwen3-1.7B four-bit base/adapter,
native thinking, the same fixed few-shot system prompt, seed42, temperature0.6,
top-p0.95/top-k20. Baseline weights stay frozen. A separate rank8 q/v LoRA branch
continues the accepted adapter with one shuffled pass, LR1e-5, batch1/accum4,
clip1, assistant-only cross entropy. No RL, model-generated training labels,
heldout-response recycling, or default replacement. Smoke2updates from the parent;
pilot starts afresh from the parent. Maximum1536training tokens, no truncation.

Two tools: bounded exact calculator and read-only history bound by the host to a
validated journal. History fixtures are simulator-generated, NOT model-extracted:
this isolates learning to call/read tools from story ingestion. Model sees declared
entities and committed step count, never reference queries or hidden story state.
Maximum2tool calls/3responses per task;4096tokens per response/12288total,8192context.
Final actions: tool call, answer string, or clarification with field+question.
Unknown/unheld values render as strings "unknown"/"unheld". No fallback solver.

Training: 48calculator tasks +48history tasks, each with call and result-to-answer
examples;16no-tool and16clarification examples;64prior training-only extraction,
32prior training-origin prose and32new arithmetic/copy/sort preservation examples.
Total352examples,88updates. Short checked explanations teach action choice, not
claims about access to another model's private reasoning. Eval entities/numbers
and task IDs are disjoint from new training tasks. All files hashed before runs.

## Evaluation and adoption

32fresh tasks:8calculator,8history,8no-tool,8clarification. Report exact first
request, correct final answer, tool success, unnecessary calls, and clarification
field/question. Clarification score requires the right field and a question;
read outputs for whether that question really resolves the missing information.
Arguments use strict canonical equality; equivalent arithmetic formatting may
therefore lose that metric while still answering correctly. Report separately.
Retain old64event heldouts and6objective+2prose probes as preservation checks;
prose reviewed manually, never counted as automatically correct.

Adoption requires >=29/32fresh correct,>=7/8each category, at least2net new correct
unless baseline>=31/32 (then non-regression only establishes a ceiling result,
not training benefit), no previously correct preservation regression, and no
material prose degradation. No larger claims from this small controlled suite.
A failed gate keeps the original default. No additional candidate or sweep.

## Bounds

One GPU process at a time. MLX live+cache/peak<=11GiB, RSS<=8GiB, new system
swap<=128MiB. Training smoke<=300s,pilot<=2700s; each evaluation arm<=1200s.
Stop on resource failures. Snapshot code/data/protocol, preserve failed runs.
No original reserved final/confirmation suite access. No merge/push/delete.
