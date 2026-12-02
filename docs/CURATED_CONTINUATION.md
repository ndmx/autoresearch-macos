# Curated-direct continuation

September 25, 2026. Protocol fixed before continuation results. User prediction:
"Both fit training, but unseen stories remain difficult."

Hypothesis: extending the SAME curated-direct training may resolve seed 43's
69.8% training fit, while held-out wording/order/length remains a separate test.
Continue both original curated-direct checkpoints (seeds 42/43) from 2,000 to
5,000 total updates. No data, architecture, optimizer settings, loss, tokenizer,
prompt or decoding changes. Same 672 train / 240 development stories. No final
test access, new data, extractor training or 20M runs.

Two full continuations, each capped at 240 training seconds for 3,000 additional
updates, plus 600 seconds supervision allowance for verification/evaluation. Stop
at the cap if needed; do not add runs adaptively. Preserve parent snapshots and
copy their recorded source/data/tokenizer into new snapshots. Load full Adam,
batch cursor and CPU/MPS/Python RNG state; preserve old checkpoint identity.

Before full runs, one two-update equivalence smoke per seed: compare uninterrupted
two updates versus one update, serialize/reload, then another update. Require
exact batch IDs, batch cursor and RNG equality; numerical thresholds below apply
only to state AFTER GPU updates. Restoration itself must remain bit-exact.
Smoke branches are disposable new snapshots, never continuation parents. Before
ANY updates in each run, reproduce ALL240 parent development predictions exactly.

Primary reliability: >=95% final answers and >=90% both-correct pairs in EVERY
category, BOTH seeds; training fit >=95% each. Report training fit separately from
transfer. Compare each seed's own 2,000-update scores to its 5,000-update scores;
report any regression, not only improvement. No equal-budget advantage claim
against the original-data or hybrid arms, which remain at 2,000 updates. No resumed
throughput comparison. Report sampled driver/live memory, not continuous peaks.

## Adapter verification note

Initial seed 42 smoke `curated-continuation-20260925T140012Z-25628d` failed exact
split comparison. Diagnosis reproduced PyTorch CPU Adam step tensor aliasing of
supplied state: the disposable first branch mutated its in-memory source object.
No saved parent changed. Adapter now clones checkpoint trees before restoring,
so branches have independent state. A repaired smoke is required before full
training; this is an implementation repair, not adaptive model selection.

The repaired exact-check smoke also failed on minute post-update differences.
A diagnostic snapshot (`curated-continuation-20260925T140152Z-74ce1b`) measured one
model value differing by 3.7253e-9 and Adam first moments by at most 4.5475e-13;
batches, losses, counters and RNG were exact. Before full training, amend the
post-update check to absolute tolerances 1e-7(model/loss) and 1e-9(Adam), rtol 0.
Other state and all 240 parent generations remain exact; full restoration is
bit-exact. This does NOT claim bit-identical GPU updates. Failed verification
snapshots remain intact; no model-selection or full-training outcomes were used.

Seed 43 revealed float32-rounding differences up to 1.1921e-7 in parameters and
3.7253e-9 in Adam moments, exceeding the first thresholds despite bit-exact
restoration and matching losses/batches/RNG. Enabling deterministic algorithms
also did not eliminate this backend effect; that diagnostic flag is NOT used
in final runs, preserving the parent's runtime mode. Final post-update tolerances
are 1e-6 for model parameters and 1e-7 for Adam state (absolute, rtol 0), with loss
atol 1e-7. Exact restoration, counters, batches, RNG and all parent predictions
remain mandatory. No full continuation has run while establishing these checks;
this amendment is based on diagnostic numerical differences, not task accuracy.
All failed diagnostic snapshots are retained. Do not describe this as bitwise
GPU reproducibility or compare resumed throughput.

## Completed results

Both full runs reached 5,000 total updates (3,000 additional), within their caps.
Seeds 42/43 took 144.5/143.4 training seconds; additional supervised target tokens
144,360/144,359. These resumed times are not throughput comparisons.

| Seed | Training accuracy before → after | Dev answers before → after | Both-correct pairs before → after |
|---|---:|---:|---:|
| 42 | 100% → 100% | 219/240 → 220/240 (91.7%) | 100/120 → 101/120 (84.2%) |
| 43 | 469/672 → 672/672 (100%) | 132/240 → 183/240 (76.3%) | 23/120 → 71/120 (59.2%) |

Prediction supported in this suite: both fit training perfectly, while transfer
remains imperfect and seed-dependent. Seed 43's underfitting was resolved, but
it did not catch seed 42. More training helped the weaker seed substantially;
it barely changed the stronger seed. Seed 42 regressed from 43/48 to 41/48 on the
combined unfamiliar-wording/order group, despite a small overall improvement.
No seed passes every category gate, so the joint reliability gate fails.

| Development group | Seed 42 answers / pairs | Seed 43 answers / pairs |
|---|---:|---:|
| Familiar wording/order | 45/48 / 21/24 | 40/48 / 16/24 |
| Unfamiliar wording | 42/48 / 19/24 | 28/48 / 10/24 |
| Unfamiliar order | 48/48 / 24/24 | 42/48 / 18/24 |
| Both unfamiliar | 41/48 / 17/24 | 32/48 / 10/24 |
| Longer stories | 44/48 / 20/24 | 41/48 / 17/24 |

Full runs:
- Seed 42: `curated-continuation-20260925T140541Z-8338e8`.
- Seed 43: `curated-continuation-20260925T140825Z-c1c923`.

Accepted final adapter checks:
- Seed 42: `curated-continuation-20260925T140435Z-5043ff`.
- Seed 43: `curated-continuation-20260925T140442Z-735e3f`.

Nine disposable diagnostic snapshots total (five failed checks, four completed),
including the two accepted final checks. They were implementation diagnostics,
not extra model-selection runs; none was used as a full-training parent.
[Complete diagnostic record](records/curated-continuation-diagnostics.json).

109 tests pass. Reporter verifies immutable parent/source/data/output hashes,
exact initial generations, optimizer counters, first batch and complete final
batch cursor, independently recounted supervised tokens, and all saved scores.
Workers reproduce all 240 final development answers after checkpoint reload.
Reporter does not itself regenerate all GPT outputs. GPU split-update equality
uses documented numerical tolerances; restored state and parent answers are exact.

Maximum sampled driver allocation 4.183GB (decimal), final live tensors 0 for both.
Driver allocations after tensor release were 1.702/1.626GB before worker exit;
these are phase samples, not continuous peaks or larger-model guarantees.
Original runs, frozen entity tracker, 20M candidate and final test unchanged.
All work local/uncommitted; no jobs or further runs queued.

[Verified results](records/curated-continuation-result.json).
The proposed broader language comparison is now complete. See
[extraction-language results](EXTRACTION_LANGUAGE.md) and the [current handoff](RESUME.md).
It preserved training trajectories and kept inspected holdouts diagnostic, using
fresh phrasing/syntax groups for its primary evaluation.
