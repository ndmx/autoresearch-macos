# Balanced object-query training

Frozen September26 before model outputs. User authorized next recommendation.
Hypothesis: balanced queried-object roles improve second-object answers; event
composition may remain weak. Change only queried role, holding stories fixed.

For each seed42/43 start BOTH arms from its saved160-update adapter. First-only
control always queries slot0. Balanced arm uses80 slot0 and80 slot1 examples.
Same160 story/task presentations in identical order,80 optimizer updates,2 micro
examples/update,AdamW2e-4,r8 q/v adapters,FP32 trainables,FP16 frozen parent, MPS.
Fresh optimizer and RNG;240 cumulative updates, not exact optimizer resumes.
Same dropout seed/order per pair. Actual target lengths/token exposures may differ;
report them. Balanced training necessarily reduces first-role exposure. Four runs
serially; no sweep.2-update longest-example smoke before pilots, never reused.

Simulator derives both objects' labels; independent rendered-sentence checker
validates all. Training story corpus unchanged. Freeze32 new familiar-template
stories across shared/unseen entities,128 questions (64 per slot), plus8 fresh
interleaved compositions/32 questions. All variants in an entity group stay together;
exact-story overlap with prior packs rejected. This tests new instantiations, not
unseen templates.64 fixed training-fit questions and8 earlier story-retention
prompts are secondary diagnostics. Original specialist final test remains unopened.

Evaluate starting,first-only,balanced checkpoints for each seed,greedy24-token
answers and96-token story continuations. Existing answer scorer unchanged. Report
per-slot/per-field scores, complete four-answer worlds, composition, training fit.
Primary success per seed: balanced beats matched control by>=8/64 second-slot
answers, loses<=4/64 first-slot answers; also retains first-slot score within4/64
of starting checkpoint. Composition no worse than control by>2/32. Both seeds must
pass. Broad-story retention unblinded grammar/coherence/premise0–2 review: full
coherence+premise count loses<=1/8 and each mean loses<=.25 versus same-seed starting
checkpoint. All gates required for promotion; small correlated sets remain limited.

Caps per process:8GiB driver,10GiB RSS,512MiB swap growth; smoke5min,pilot30min,
evaluation30min. Preserve old artifacts and all outcomes; hashes/base fingerprints,
serialized tensor checks and fresh-process adapter loading. No larger-model or
architecture change inside this comparison. Teacher/student work stays separate.

## Completed results

All four80-update training branches completed from their matched160-update starting
adapters (240 cumulative). Base weights unchanged; adapter weights changed and
serialized tensors verified. Fresh-process evaluation loaded all six saved models,
including starting controls. Both seeds pass every predeclared gate. Adopt balanced
query-role adapters as the tracking candidates; preserve earlier checkpoints and
avoid any global language-model replacement claim.

| Seed / arm | First object /64 | Second object /64 | Total /128 | Complete worlds /32 | Interleaved answers /32 | Interleaved worlds /8 |
| --- | --- | --- | --- | --- | --- | --- |
| 42 / starting | 59 | 26 | 85 | 8 | 18 | 0 |
| 42 / first | 60 | 26 | 86 | 7 | 22 | 0 |
| 42 / balanced | 63 | 55 | 118 | 23 | 28 | 4 |
| 43 / starting | 61 | 25 | 86 | 9 | 23 | 1 |
| 43 / first | 61 | 29 | 90 | 11 | 24 | 1 |
| 43 / balanced | 59 | 55 | 114 | 22 | 22 | 2 |

Balanced second-object gains versus equal-update controls:29/64 and26/64. First
object changes:+3/64 and−2/64. The latter is a real small decline, within tolerance.
Composition answers improve22→28/32 for seed42 but decline24→22/32 for seed43,
exactly the allowed two-answer tolerance. No claim of consistently improved complex
tracking. Complete-world scores show that substantial errors remain.

Fixed training-fit subset: balanced64/64 and61/64, versus control45/64 and49/64.
This64-question subset covers drop_order,object_identity,own_revisit,new_retriever;
it is not an exhaustive fit audit or a test of all difficult training categories.
Do not infer perfect training fit overall. Fresh evaluation uses32 story variants
in16 paired scenario groups; questions/variants correlate, and templates are familiar.
The composition set has only8 independent groups. This is evidence of query-role
learning, not broad natural-language generalization or universal tracking ability.

Eight-story unblinded retention review: starting full coherence+premise5/8 for both;
balanced6/8 for both. Seed42 mean coherence1.875→1.750 is a real decline; means
remain within the frozen tolerance. Single-reviewer small-set scores are limited.
Exact duplicate prompt/completion strings inherit identical ratings. No generated
teacher data or evaluation answers were fed into these training runs.

Paired training story/task order and starting adapter hashes verified. Per-arm input
exposure18,012–18,064 tokens,with total exposure difference<0.05% within each seed;
target-token counts differ429→421 and423→419. Balanced arm halves first-role
presentations to80 and adds80 second-role presentations; answer distributions
necessarily change. Four pilots took~114–115seconds each; maximum sampled Metal
driver5.230GiB,zero swap growth. One process/model at a time; no allocator override.
Evaluation1392 outputs =1344 tracking/fit answers plus48 story continuations,
~515seconds; weights unchanged throughout evaluation.

Evidence: [decision](records/smollm2-query-decision.json),
[training audit and run IDs](records/smollm2-query-training-audit.json),
[raw evaluation](records/smollm2-query-evaluation.json),
[all samples](SMOLLM2_QUERY_SAMPLES.md),
[retention ratings](records/smollm2-query-retention-review.json),
[frozen data](records/smollm2-query-balance-data.json),
[support-source snapshot](records/smollm2-query-source-support.json).
All local/uncommitted; parent and adapters remain ignored and require separate backup.

Next: the user also requested a small model borrowing SmolLM2's architecture.
Its [19.67M prototype and training smoke](SMOLLM2_STYLE_SMALL.md) are separate.
A matched small-model architecture comparison on the existing prose corpus is the
next proposed substantive training experiment. Keep tracking improvements intact;
architecture smoke does not establish better writing. No further training queued.
