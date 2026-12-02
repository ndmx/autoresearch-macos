# Frozen training-fit diagnostic

September27,2026. Sample6 complete training pairs per family using seed610109 before inspecting new outputs:24 pairs/48 prompts drawn verbatim from the training pool. All pool rows were seen in the completed run. Load only the latest pairs2400 checkpoint,FP32,native chat,greedy96 tokens, matching held-out evaluation. No weight updates. Same4GiB driver/6GiB RSS/128MiB swap-growth limits,15min maximum.

Compare semantically reviewed both-branches-correct scores with existing held-out5/24 under the same rubric/checkpoint. Verify source/checkpoint/evaluation hashes and frozen weights. No keyword-only grading. Both branches must be state-correct and normalized completions differ. Review all48 new outputs before finishing this diagnostic. A single unblinded Codex review,not independent; training success can be memorization.

Interpretation fixed before outputs:>=20/24 training pairs and a gap>=10 pairs suggests strong training fit with poor transfer;<=12/24 suggests substantial training-fit failure too; intermediate results suggest mixed limitations. Small descriptive diagnostic,not significance test. Held-out set changes wording AND names/items/rooms,so a gap cannot isolate wording as the cause. Existing held-out outputs are reused,not reselected. No new training or original-final-test access.

## Result: strong training fit, poor transfer

Frozen latest checkpoint scored24/24 sampled training pairs (48/48 branches),
versus5/24 held-out pairs (20/48 branches). Every training completion exactly matched
its target. Each family scored6/6 training pairs; held-out scores are2/6 supply,
2/6 location,1/6 ownership,0/6 tools. Gap19 pairs meets the predeclared strong-fit/
poor-transfer interpretation. Same checkpoint and frozen inference verified; no weights
changed. All48 new outputs reviewed, with state-specific rationales.

This is evidence of overfitting to the narrow training distribution. It demonstrates
successful reproduction of the sampled training patterns, not general rule learning
or proof of literal memorization as the mechanism.24 sampled pairs are not all256
training pairs. Held-out wording and entity vocabulary change together, so their
individual effects remain unresolved. Existing held-out results reused with matching
checkpoint and evaluation/review hashes; no final-set re-selection or new training.

Evaluation took64.0s, peak sampled driver1.447GiB,swap growth0.0MiB.
No jobs/reviews remain pending. Repeating the same narrow templates has no demonstrated
justification. Next proposed direction is a tracker-guided writing prototype; if the
research goal is isolating the failure cause, compare wording-only and entity-only
changes while keeping underlying facts fixed. Neither is launched by this diagnostic.

[Decision](records/small-state-fit-decision.json),[review](records/small-state-fit-review.json),
[all outputs and training targets](SMALL_STATE_FIT_SAMPLES.md). No commits/pushes;
default and original final test unchanged.
