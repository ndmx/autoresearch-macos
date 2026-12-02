# Broader event-extraction language

Protocol fixed September 25, 2026, before scores. Keep the 672 curated training
trajectories and their 5,712 event occurrences exactly fixed. Replace wording
only: twelve authored forms per action instead of three. Preserve paired-event
wording and event/role frequencies. Target action/subject/object strings unchanged.
No old development wording templates are added to training.

Two FRESH 3,539,012-parameter extractors, seeds 42/43, each 2,000 updates or 180 training
seconds; same tokenizer, AdamW .001, batch 16, clipping 1, FP32 and output allowance 20.
Same frozen 562-parameter tracker and typed output validation. Reuse existing
2,000-update extractors as matched baseline weights; evaluate both on the SAME
new suite. Verify baseline outputs on all 240 old development stories exactly.
One 20-update pipeline check before the two full runs; no adaptive extensions.
Supervisor allowance training cap plus 900 seconds for both-model evaluation.

Primary new suite: 240 stories/120 pairs, new canonical trajectories disjoint from
previous curated train/dev. Five 48-story groups: familiar new-training wording,
unseen cleft/relative sentence forms using familiar action vocabulary, unseen
verbs/location vocabulary in simple forms, both new, and familiar wording at
length 15. Lexical/both groups also retain held-out setup orders; the tracker
previously handled these, but do not call this a perfectly orthogonal linguistic
ablation. Same four names, two object names, three rooms; one object/two people
per story, move/place/one pickup only. No pronouns, ambiguity or illegal events.
Old 240 development stories remain separately labeled diagnostics, not primary.
Original reserved final test remains unopened.

New syntax and lexical/combined templates are never in training. Audits verify
unchanged semantic trajectories, replayed labels and zero exact event-prompt
training overlap in those three groups. Finite authored templates remain related;
not a test of unrestricted natural language. Validate training template coverage.

Report exact extraction by action/category, malformed outputs, full state
trajectories, final answers and both-correct pairs. Primary inference uses only
schema/visible observations. Gold events/states score outputs only. Invalid
events fail affected stories, with no oracle repair. Oracle tracker ceiling is
separate. Primary reliability: >=95% answers and >=90% pairs in EVERY new group,
BOTH seeds. Improvement gate: >=5 percentage points in pooled NEW story accuracy
versus old extractor, BOTH seeds; report all category regressions. Also require
>=95% training answer accuracy. Same updates/targets, not equal FLOPs or time.
20M track and direct-answer models unchanged. Save data/source/checkpoints,
predictions and memory phase samples. No commits or publication.

User prediction: "Both new structures and new verbs become reliable."

Interpretation limit: in this world, each action has a unique argument-type
signature (person→room, object→room, person→object). An extractor can therefore
succeed on a new verb by recognizing entity roles/order, without learning that
verb's general meaning. This is useful scoped extraction, not proof of broad
verb understanding. Same-argument contrasting actions such as pickup/drop would
need a separate simulator/tracker extension and controlled evaluation.

## Completed results

User prediction was that both new structures and new verbs would become reliable.
Not supported by these runs. Both fresh extractors completed 2,000 updates and fit
all 672 training stories/pairs; training action triples were also checked in the
saved extraction records. Update and supervised-target-token counts exactly
match the corresponding baseline (186,261/186,135 tokens, seeds 42/43).
New training took 72.5/73.4seconds. One 20-update pipeline check completed first.

Primary new-suite final-answer accuracy (each group 48 stories):

| Group | Seed 42 baseline → broader | Seed 43 baseline → broader |
|---|---:|---:|
| Familiar training forms | 18.8% → 100% | 39.6% → 100% |
| New sentence structures | 45.8% → 52.1% | 54.2% → 89.6% |
| New verbs/location vocabulary | 62.5% → 20.8% | 43.8% → 27.1% |
| Both new | 0% → 31.3% | 31.3% → 29.2% |
| Longer stories, familiar forms | 0% → 100% | 41.7% → 100% |
| Overall 240 stories | 25.4% → 60.8% | 42.1% → 69.2% |

The predeclared pooled improvement gate passes, but the reliability gate fails
for both seeds. The pooled gain includes newly taught forms used in fresh stories;
it is not evidence of consistent unseen-language transfer. Both-correct new-suite
pairs rise 24/120→50/120 and 6/120→67/120. Within new-verb stories the new models get
only 1/24 and 0/24 pairs right; both-new groups have 0/24 pairs in both seeds.

A clearly labeled POST-HOC aggregation of the three unseen-language groups
(144 stories, excluding familiar/long groups) shows baseline→new answer accuracy
36.1%→34.7% for seed 42 and 43.1%→48.6% for seed 43. These pooled numbers do not replace
the predeclared gate. Their pair scores are 31.9%→2.8% and 5.6%→26.4%. Report the
regressions, not only higher overall accuracy. Old 240 diagnostics are separately
retained in the full record, not mixed into the primary score.

Errors include valid but wrong events, not just malformed strings. Seed 42 maps
"Maya travels to the garden." to `place key garden`, and
"The person taking the book is Maya." to `place book garden`.
The typed schema validator accepts these if entities are declared, even though
they do not represent the visible event. It rejects invalid triples such as
`move Leo key`. All failures count; none are repaired with oracle events.
Gold-event tracker ceilings remain separate from primary hybrid results.

Runs:
- Smoke: `extraction-language-20260925T141942Z-b09872`.
- Seed 42: `extraction-language-20260925T142131Z-df5292`.
- Seed 43: `extraction-language-20260925T142345Z-dc9570`.

114 tests pass. Dataset regeneration, fixed training trajectories/targets,
source/data/output/baseline hashes, matching architecture/update/target-token
budgets, Adam counters, all saved scores and complete own-state tracker replay
verified. Baselines reproduce all 240 old outputs exactly. New workers reload-check
four examples; reporter rescores saved GPT outputs rather than regenerating all.
Max sampled MPS driver 1.629 GB(decimal); final live tensors zero. Phase samples
are not continuous peaks or larger-run guarantees. Both full runs stopped normally.
Original final test, parents, direct models, frozen tracker and 20M data unchanged.

[Dataset manifest](records/extraction-language-manifest.json).
[Verified results](records/extraction-language-result.json).

The structured-extractor comparison is now completed: see [protocol/results](STRUCTURED_EXTRACTION.md). The current next task is in [RESUME.md](RESUME.md).
