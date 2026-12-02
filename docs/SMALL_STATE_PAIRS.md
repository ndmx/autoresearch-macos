# State-sensitive paired continuations

Frozen September27,2026, before training or new model outputs. User approved paired-state supervision with retained existing abilities.

Four families: available/exhausted liquid; object inside/beside moved bag; owned/borrowed item; one/two tools for simultaneous work.256 paired situations generate512 supervised continuations. Only one causal fact changes within a pair. A new small deterministic state machine replays target actions, checks preconditions and final goals, and rejects the opposite branch's target plan. This checks symbolic target consistency, not the truth of arbitrary prose; the rendered templates also receive a separate Codex review. It is not the learned tracker and is not an independent semantic oracle.

Story pool consists of512 paired rows plus512 sampled existing ordinary prose/state summaries; original1024 tracking and512 instruction rows retained. Same40/40/20 mixture by example means approximately20% paired,20% ordinary,40% tracking,20% instructions overall. Fixed2400 updates, two examples per update, each pool sampled without replacement before reuse; assert all2560 rows seen. Keep pair group membership for audit and joint evaluation; training rows need not be adjacent. Targets are correct continuations only, no RL or hidden reasoning traces.

Continue latest coverage2400 adapter with fresh optimizer. Same360M frozen base and r16/alpha32/dropout0.05 q/v LoRA,FP32,fixed256 padding and loss mask only. Seed42,AdamW5e-5,100 warmup,cosine to10%,clip1. Save600/1200/1800/2400 and optimizer/RNG state. Fixed2400 endpoint; development NLL diagnostic only. Six-update smoke,65min training cap,estimated40min. Sampled4GiB Metal driver/6GiB RSS/128MiB swap growth caps; stop on failure,no retry. One serial supervisor trains,evaluates,scores then stops. No duplicate launch or automatic promotion.

Fresh evaluation:24 counterfactual pairs (48 prompts),128 tracking,32 instructions,32 composition. Pair checks withhold exact sentences,names,objects and room labels, but retain the four rule families; not a test of arbitrary unseen world rules. Also reuse the24 coverage prose prompts as explicitly known retention checks, NOT a new generalization test. None enters training. Baseline is unchanged coverage2400,compared with new endpoint;528 outputs total. Greedy native chat96 tokens for both prose/pairs,48 instructions,24 tracking,FP32. Frozen inference weights.20min evaluation cap and same memory limits.

Frozen gates: at least16/24 pairs have BOTH branches state-correct, AND improve by at least8 complete pairs over baseline. Identical normalized answers to both branches cannot pass. A state-correct branch must advance the stated goal, obey changed-state prerequisites, and introduce no contradictory ownership,location,quantity or tool count; generic avoidance without resolution is not success. Free text needs a hash-bound unblinded Codex review, not keyword matching. Record each of48 branches per model with state_correct and rationale; pair decisions derive from branch decisions.

Retention gates: tracking loses at most4/128,instruction at most2/32; ordinary prose full coherence+premise loses at most2/24 and each0–2 grammar/coherence/premise mean loses at most0.25. All144 generated prose/paired outputs need review. Same0/1/2 prose rubric as coverage. Composition reported separately. Single seed exploratory recipe; changing data and continuing training does not isolate data causality. Gates pass only with complete reviews; no promotion from lower loss. Independent-seed confirmation would be a later decision.

[Target examples](SMALL_STATE_PAIRS_TARGETS.md). Dependencies Torch2.6.0,Transformers4.49.0,PEFT0.14.0,Accelerate1.15.0. Previous artifacts,default and original specialist final test remain unchanged.

## September27,2026 — final result: paired objective and prose retention fail

All2400 updates completed in38.32min, then6.37min frozen evaluation. Peak sampled
driver2.735GiB,no swap growth. Every training row seen. Verified4 checkpoints,
528 outputs, source/data/protocol hashes, frozen base, changed adapter and unchanged
inference weights. All144 prose/paired outputs now reviewed; no review remains pending.
Baseline24 prose outputs exactly match the previously reviewed coverage outputs;
ratings reused only after prompt/completion equality verification.

| Check | Starting coverage2400 | New pairs2400 |
|---|---:|---:|
| Tracking answers |117/128|128/128|
| Complete tracking worlds |24/32|32/32|
| Instructions |26/32|26/32|
| Interleaved composition |21/32|29/32|
| Complete composition worlds |0/8|6/8|
| State-correct paired branches |13/48|20/48|
| Both branches correct |4/24|5/24|
| Ordinary prose full coherence+premise |10/24|4/24|

Complete pairs by family: supply0→2/6,location0→2/6,ownership2→1/6,tools2→0/6.
One new-model pair has identical completions and cannot pass. Required16/24 and
+8 complete pairs both fail. Ordinary prose loss6 exceeds allowed2; tracking and
instruction retention pass. Overall experiment fails; do not promote as a prose model.

Review is a single unblinded Codex assessment,not independent/human. Plausible
alternative actions,including self-service and implicit handling,were allowed;
not exact target matching. Each of96 paired branches has a public rationale.
Ordinary prose checks are known retention examples,not new generalization evidence.
Examples of remaining failures: wrong drink recipient, invented Yoko, object retrieved
from bag despite being left beside it, invented ownership, and unallocated second tools.
The ordinary empty-jug story still invents remaining juice; two marbles become four.

Conclusion: substantial measured structured tracking gains do not establish successful
free-text state-sensitive continuation. This recipe failed to transfer reliably and
harmed ordinary prose. Additional exposure/changed mixture may contribute to the
tracking gain; no matched unchanged-data continuation control isolates causality.
Do not claim training improved general reasoning or prose.

Stop this recipe; no new training queued. Preserve checkpoint as a narrow tracking
candidate,keep earlier/default adapters unchanged. No commits/pushes. Original final
test unopened. Before any further training, inspect whether failures already occur
on training-format paired prompts versus held-out wording, using frozen checkpoints
and a bounded diagnostic. This would distinguish a fit problem from transfer failure;
it is proposed only,not another run launched from this failed result.

[Decision](records/small-state-pairs-decision.json),
[all144 generation reviews](records/small-state-pairs-generation-review.json),
[outputs](SMALL_STATE_PAIRS_SAMPLES.md),[closeout](records/small-state-pairs-closeout.json).
