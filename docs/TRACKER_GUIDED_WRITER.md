# Tracker-guided writer prototype

Frozen protocol September27,2026. User authorized comparing same writer alone versus supplied with verified state and valid next actions. Structured-event input only; no natural-language parsing claim. Deterministic tracker/planner/guard are authored code,not learned models.

16 new cases (four families × two item/name variants × two branches), reflecting supply consumption,bag movement,ownership and tool removal. Tracker applies structured events,planner selects actions by resulting state,executor checks preconditions and goal. Textual story is a deterministic rendering of the same events. Gold state and plan are deliberately supplied to guided writer; improvement would be a system result,not learned reasoning. New exact stories; same familiar rule families,not open-world evaluation.

Writer is frozen latest360M paired2400 adapter. Baseline: story only. Guided: same story plus JSON current state,JSON verified actions,and instruction to express exactly these actions. Same system message,native chat,FP32,greedy96 tokens;32 raw outputs. No training or stronger-model download.4GiB driver/6GiB RSS/128MiB swap-growth caps,15min deadline,no retries.

Guard accepts only complete sentences from a small declared grammar that map to typed actions. It parses the whole output,checks sequential preconditions and goal,rejects actions after goal completion, and otherwise substitutes deterministic rendering of the verified plan. Unsupported fluent paraphrases may be rejected. This is NOT a general prose semantic checker. No model-generated fact enters authoritative state. Every delivered string is revalidated. Report raw model quality,guard acceptance/false rejection, fallback fraction,and final hybrid validity separately. Do not credit fallback correctness to model.

Frozen descriptive gates: guided raw state-correct outputs improve by>=4/16 over baseline without reducing readable-completion count. Raw state-correct must advance requested goal,obey state and avoid contradictions; readable means grammatical/coherent complete continuation. Single unblinded Codex review of all32 raw outputs,not independent. Hybrid delivered outputs all16 must validate symbolically. A useful model-writer integration additionally requires at least8/16 guided outputs accepted automatically (fallback<=50%). Falling back everywhere proves only deterministic template reliability. Final delivered prose is reviewed for readability too. No broad model promotion or automatic training.

Executable prototype: `python3 scripts/tracker_guided_writer.py examples/tracker-writer-case.json --draft 'Mina refills the jug with mango juice. Mina pours one cup of mango juice for Reed.'` Returns state,plan,source attribution and verified text. Empty draft intentionally demonstrates fallback.

## Completed prototype and comparison

All32 raw model outputs and16 guided deliveries reviewed. Same frozen checkpoint,
no training. Runtime56.5s,peak sampled Metal driver1.532GiB,
swap growth0.0MiB. Source/data/protocol/engine and output hashes verified;
inference weights unchanged. Nine tracker/guard tests pass. CLI demo verified that
attempting to pour an empty jug is rejected and replaced with refill-then-serve.

| Measure | Story only | State + plan guidance |
|---|---:|---:|
| Raw state-compatible continuations |8/16|10/16|
| Raw readable continuations |8/16|11/16|
| Raw outputs accepted by closed grammar |1/16|0/16|
| Deterministic fallbacks |15/16|16/16|
| Delivered symbolic validity |16/16|16/16|

All16 guided deliveries are readable in review. These successes are deterministic
renders of verified plans: ZERO guided model drafts were delivered unchanged.
Ten semantically reasonable guided drafts were also rejected by the strict grammar.
Guard rejection is NOT evidence all drafts are wrong; it is a significant interface
limitation. Raw state-compatible is weaker than exact plan-following: several valid
continuations add narrated actions beyond the supplied plan. Small unblinded sample,
not statistical evidence or broad reliability guarantee.

Frozen raw gain threshold+4 fails (observed+2). Readability retention and hybrid
symbolic validity pass. Model-usefulness criterion>=8 accepted drafts fails.
The prototype establishes a working structured-event→valid-action→checked-renderer
pipeline for these four families,not a successful free-prose model or learned tracker.
Both arms have access to the same fallback only in their separately reported delivery
results; the baseline RAW comparison has story input only. No hidden credit to model.

No further training/model promotion. For useful reliable output now, the deterministic
renderer is sufficient within this narrow schema. For richer prose, next define a
verifiable output contract or test the existing stronger writer under a new frozen
comparison; do not simply widen acceptance rules to fit these16 observed answers.
Natural-language event extraction remains outside this prototype.

[Decision](records/tracker-writer-decision.json),[review](records/tracker-writer-review.json),
[raw and delivered samples](TRACKER_GUIDED_WRITER_SAMPLES.md),
[example input](../examples/tracker-writer-case.json),
[prototype](../scripts/tracker_guided_writer.py). All work local;no commits/pushes.
