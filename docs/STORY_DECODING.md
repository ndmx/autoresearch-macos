# Frozen story decoding comparison

September 25, 2026. User authorized the next decoding comparison. No training.
Hypothesis: nucleus sampling reduces greedy loops, but may leave premise and
story-logic errors. This tests generated behavior, not additional learning.

## Fixed design before generation

Parents: final large42/43 checkpoints from story-scale-20260925T165227Z-84d6fa.
Verify parent input/output/source hashes and model fingerprints; keep weights frozen.
Eight newly authored prompts in [configuration](../experiments/story-decoding-v1.json),
fixed before scoring. Check exact normalized prompt substring overlap against both
story packs; report it, not a guarantee against conceptual/semantic overlap.
No old eight prompts or specialist final test. No corpus or checkpoint changes.

For each model: greedy once per prompt, plus nucleus top-p0.9 / temperature1.0
with random seeds101/202/303 per prompt. CPU float64 probabilities, stable descending
sort, retain the smallest prefix whose cumulative probability reaches0.9 (including
crossing token), renormalize and sample. No repetition penalties, token bans,
resampling, best-of selection or other configurations. Independent RNG per story,
seeded from SHA256 of base sampling seed and prompt index; same RNG seeds across models.
Stop on BOS or reserved EOS1; allow newline; cap96 new tokens for both decoders.
All64 continuations saved, including failures and early endings. At most6,144 generated
content tokens per pass; one complete deterministic replay. Sequential models,
no optimizer/backward calls; inference cap900 seconds. Small unit tests precede run.

## Scoring fixed before results

Completion-only, lowercase word4-grams: repeated fraction = (number of4-gram positions
minus number of unique4-grams) / positions;0 when fewer than4 words. Report word/token
lengths and stop reasons alongside this measure so early ending cannot hide loops.
Mean equally across8 prompts; sampling averages3 trials within each prompt first.
No confidence intervals treating correlated samples as independent models.

Rate ALL64 completions shuffled with decoder/model/random-seed labels hidden:
grammar0 pervasive malformed clauses /1 mixed errors /2 mostly grammatical;
coherence0 contradictory/disconnected actors or events /1 understandable but flawed
local progression /2 consistent sensible progression;
premise0 abandons or contradicts prompt /1 retains core situation without meaningful
progress /2 meaningfully continues it. Cutoff alone not penalized; fantasy alone
not incoherence. Single-reviewer ratings, not a strong blinded benchmark.

Adopt sampling as a tentative story-inference default only if BOTH model seeds:
- Reduce mean repeated4-gram fraction by at least0.05 absolute.
- Do not lower mean grammar, coherence or premise ratings.
- Have no empty completions and mean word length at least80% of greedy.

Separate useful-story milestone: at least75% of ALL sampled completions per model
score2 on each of grammar, coherence and premise simultaneously. Do not confuse
repetition reduction with reliability. Report each sampling seed as well as aggregate;
never select a seed. On failure, preserve evidence; no adaptive decoding/training sweep.

Snapshot config/source/protocol before generation; save all token IDs, stop reasons,
raw text and weight hashes before/after. Reproduce every output from reloaded
checkpoints; independently recompute metrics and nucleus membership in tests.
Prior held-out loss is unchanged with frozen weights, not a new loss improvement.
Everything local/uncommitted. User prediction before generation: reduce repetition, but leave story-logic errors.


## Results and decision

Completed `story-decoding-20260925T174340Z-49e707`. User prediction was reduced
repetition with remaining story-logic errors. Repetition did fall sharply, but the
tradeoff was worse grammar, coherence and premise retention in both models.

| Model seed | Greedy repeated4-grams | Sampled repeated4-grams | Grammar G→N | Coherence G→N | Premise G→N |
|---|---:|---:|---:|---:|---:|
| 42 | 8.576% | 0.404% | 2→1.292 | .625→.042 | .625→.250 |
| 43 | 4.244% | 0.087% | 2→1.042 | .250→.083 | .250→.167 |

Grammar/coherence/premise are subjective means out of2. Repetition is the mean
completion-only repeated4-gram fraction, not percentage of stories that repeat.
Greedy8 / sampled24 outputs per model; sampled means include all three random seeds.
Every output reached96 tokens: no empty/early-stop shortcut. Mean word counts
42:64.75→60.71;43:63.25→60.38. All length checks pass. Relative repetition decreases
95.3%/98.0%, but this metric alone does not imply better prose or reasoning.

**Reject this sampling configuration as the default.** Both models fail grammar,
coherence and premise retention. Fully successful joint rubric scores:0/16 greedy
and0/48 sampled, failing the separate75% milestone. The seed43 absolute5-point
repetition gate was unattainable because its greedy baseline was below5%; this
fixed-threshold limitation does not alter the decision, which independently fails
all three quality-retention criteria. Do not change the gate after seeing results.

Examples of failures include losing the scarf-return promise, confused actor roles,
and malformed words under sampling. Greedy often remains grammatical but repeats
or switches to an unrelated outing. Reduced repetition does not repair these
learned weaknesses. No conclusion that every possible sampling setting fails.

## Verification

153 tests pass, including six focused sampler checks: exact cutoff/crossing token,
full/tiny nucleus, independent membership oracle, RNG separation, repetition and
MPS CPU conversion. Initial attempt `story-decoding-20260925T174232Z-92bd3b` failed
before sampling because MPS rejects direct float64 conversion. Preserved snapshot;
fixed CPU transfer first, then float64. Same protocol/settings; no sample selection.

Verified216 parent hashes plus64 current input/source/output hashes on replay.
No exact normalized prompt substrings in53,200 old/new story records; not proof
against semantic overlap. All64 token sequences/text/stop reasons reproduced from
reloaded parents. Weight fingerprints unchanged before/after both generation and
replay. No optimizer updates or training; prior held-out losses are not newly improved.
Generation41.39s, replay40.15s. Phase-sampled driver max6.576GB, live tensors.0776GB;
after release0 tensors/.0751GB driver. Not continuous/transient peak measurements.
All workers exited. Local/uncommitted; original final test and old snapshots untouched.

[Machine-readable results](records/story-decoding-result.json),
[all readable samples](STORY_DECODING_SAMPLES.md),
[shuffled review](records/story-decoding-review.json),
[hidden-label inputs](records/story-decoding-blind.json),
[label key](records/story-decoding-key.json),
[replay verification](records/story-decoding-verification.json).

## Next proposed task

No further decoding sweep. Keep the broader corpus and architecture fixed. Propose
one additional8.4M-token training block for BOTH larger-data parents, defining the
continuation learning-rate/optimizer schedule and retention/quality gates before
launch. Compare frozen parents with intermediate/final checkpoints using common
held-out loss and all story samples; preserve failures and stop at the budget.

Rationale is a hypothesis of undertraining: the preceding larger-data loss fell
from about2.0 to1.5 with added exposure, and8.4M training tokens had not covered even
one pass through the11.6M-token corpus. This is evidence to test further training,
not a guarantee that it fixes coherence. Unlike this decoding diagnostic, that
experiment would update weights. No additional data, architecture change, RL or
training run is authorized/started merely by this recommendation.
