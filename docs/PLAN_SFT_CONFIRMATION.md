# Frozen adapter confirmation on fresh stories

September27,2026. User explicitly chose fresh testing rather than more training.
Reuse original parent and exact successful160-update adapter. No weight updates.
32 new task prompts,16 contrasting pairs,8 per family; new entity combinations and
new sentence structures throughout. Focus supply/tools failures while retaining
location/ownership coverage.8 fresh prose prompts. Cases use same deterministic
rules and supplied verified state/plan. This is development confirmation, not original
final test or evidence of independent tracking. Data fixed before inference.

Validate every target against executor, reject opposite-branch target, check no
exact prompt overlap with prior training/evaluation. Greedy96, native chat, FP16
base and unchanged FP32 adapter. Separate processes, cleanup every8 generated tokens.
11GiB driver/8GiB RSS/128MiB swap growth,15min per arm; stop on failure. No retries,
prompt selection or training. Record source/data/weights/outputs and hashes.

Original gates retained prospectively: adapter full-plan>=24/32 and gain>=8 over
parent, prose consistent/coherent count no more than1 below parent. Review all80
outputs, plus family and both-branch scores, fixed/regressed cases. Full plan requires
all supplied actors/actions/order and no extra actions. Canonical grammar diagnostic
only, no fallback credit. Single unblinded Codex review, not independent judge.
Keep prior results separate; fresh evidence can fail even if original pilot passed.
No automatic global default change or further training after this check.

## Completed outcome

All80 generations reviewed; no new training or model/default changes.

| Measure | Original parent | Frozen adapter |
|---|---:|---:|
| Full-plan correctness |16/32|28/32|
| Both branches correct |3/16|13/16|
| Supply |5/8|8/8|
| Location |4/8|8/8|
| Ownership |5/8|7/8|
| Tools |2/8|5/8|
| Prose consistency/coherence |6/8|6/8|
| Canonical grammar acceptance |0/32|19/32|

Original gates pass:28>=24, gain12>=8, no prose-count decline.13 errors repaired,
1 previous success regressed (self-return instead of owned-ukulele storage). Tools
still omit separate equipment, share one chisel, or add paintbrush table-return.
All supply/location cases pass in this set, not a guarantee of general reliability.

Prose score measures consistency, not polish. Some pass-rated outputs contain odd
noncontradictory embellishments: new package errand, ambiguous repainting, cups under
cloth, temporary puzzle-piece storage. Two clear adapter failures remain: kite flies
before snag release, flour spread across table yet table called clean. Do not describe
6/8 as strong prose quality. Single unblinded review,8 prompts, subject to judgment.
Task scoring permits paraphrases;19 canonical passes undercount28 semantic successes.
No grammar broadening or fallback credit used. Parent2 truncated outputs counted as
failures;adapter0. All prompts include gold facts and plans; no independent tracking claim.

Inference weights unchanged, exact adapter checksum retained, all provenance hashes
verified. Parent90.8s,peak4.530GiB;adapter76.6s,peak4.476GiB. Both zero new swap.
Nine tracker tests and Python compilation pass. No jobs/reviews pending. Earlier run
snapshots and original final test untouched. Work local and uncommitted.

[Decision](records/plan-confirmation-decision.json),
[review](records/plan-confirmation-review.json),
[samples](PLAN_SFT_CONFIRMATION_SAMPLES.md),
[confirmed candidate](records/plan-confirmation-candidate.json).
Next: opt-in tracked-writer integration with explicit model/fallback attribution and
existing validation; no automatic training or global default switch.
