# Resume here

Last updated: October 1, 2026. Chronology: [PROJECT.md](PROJECT.md).

## Goal and working agreement

User is learning CS by building useful models. Understand -> predict -> build ->
measure -> explain. Keep tracking specialist and general-language experiments
separate. User now explicitly authorizes downloading and mixing suitable datasets.
No commits/pushes, source-data deletion, sibling Orchestra changes, automatic
sweeps or unrequested subagents. Original final test stays frozen/unopened.
Ignored datasets/weights are local, not Git-backed. Read [structure](STRUCTURE.md),
[guide](GUIDE.md), [discipline](../program.md).

## Current stopping point: all48 memory comparison outcomes verified

User authorized2.5GiB (2560MiB) swap growth. Project-memory CLI/evaluation and
continuation use that allowance; shared unrelated callers retain128MiB.
Continuation `project-memory-continuation-20261001T155859049041Z` recorded45 new
outcomes plus3 unchanged inherited ones. All48 slots covered. Same prompts,
notebooks, labels, model, seed, sampling and scoring. No training/default change.

Primary: raw0/24, memory9/24;9fixes,0regressions. Memory exact queries7/20;
knowledge cutoff0/4, clarification0/4, conflict2/4. Unsupported assertions raw8,
memory10. Acceptance FAILS; integration remains experimental opt-in. Raw12
failed generations (11token limits,1unfinished thinking),4invalid answers,8wrong
answers; memory21answers/3rejected calls. See [results](PROJECT_MEMORY_INTEGRATION.md),
[record](records/project-memory-2560-results.json), [audit](records/project-memory-2560-audit.json).

Run597.31s; MLX peak2.002GiB/RSS1.321GiB,zero observed swap growth. Do not infer
that the higher cap caused completion. Final bookkeeping assertion failed AFTER
all outputs were saved: parent/output lists aliased in memory. Actual parent file
unchanged. Snapshot preserves failed status; independent audit verifies all48
outcomes,24calls,17source/2data files and unchanged model/parent hashes. Fixed live
runner to deep-copy parent outputs and tested the boundary. No inference rerun.
Seven resource tests and four continuation tests pass this turn.

No running jobs, commits, pushes, weight updates or original reserved-test access.
Next: caller-supplied fact date/knowledge cutoff to separate intent selection from
memory resolution, with fresh cases/protocol for any model comparison. Do not
reuse this completed evaluation as fresh evidence or train on its failures.

## Previous stopping point: authorized restart hit the512MiB swap guard

User said "restart it". Implemented and tested a continuation that preserves the
three completed outputs and resumes only45 unfinished slots. Run
`project-memory-continuation-20260930T132118138738Z` stopped in4.51s during Cedar-02/raw,
with zero new completed outputs. System-wide swap growth1703.69MiB exceeded512MiB;
MLX peak1.991GiB and RSS1.120GiB stayed below their limits. No further retry.
The swap measure is system-wide; do not attribute all growth to the model process.

Three new continuation tests pass. CPU audit verifies17 source files,2 input files,
all3 inherited outputs and2 tool calls, unchanged parent hash and unchanged model
files. See [record](records/project-memory-continuation-results.json) and
[audit](records/project-memory-continuation-audit.json). Original comparison remains
incomplete:3/48 outputs. Both interrupted attempts preserved; no running jobs.
No training, prompt tuning, weight/default change, commits or pushes.

Next: resolve system memory pressure or explicitly revise the resource policy
before another authorized continuation. Preserve all completed records, frozen
questions, prompts, weights and scoring. Do not automatically retry or increase
limits again. No reliability improvement claim is established.

## Previous stopping point: project-memory swap allowance increased

User requested raising the128MiB allowance. Project-memory CLI/evaluation now use
512MiB maximum system-wide swap growth; shared runtime callers retain128MiB by
default. MLX11GiB, RSS8GiB and20-minute guards remain. See
[resource amendment](PROJECT_MEMORY_RESOURCE_AMENDMENT.md). Six resource-guard
checks and14 integration tests pass. No inference was restarted. Original partial
snapshot/protocol remain unchanged; future run metadata records512MiB.

Next: implement a separately recorded continuation for the45 incomplete slots,
using the user-authorized512MiB allowance and unchanged prompts/data/weights/scoring.
Preserve the3 completed outputs and document the interrupted attempt.

## Previous stopping point: model-memory integration; comparison resource-stopped

User authorized integration. Added opt-in `scripts/use_project_memory.py` CLI and
`memory_agent.py`: same frozen accepted direct-event adapter chooses a read-only
notebook query; host returns exact answer, active citations and correction lineage.
Raw mode answers from structured records. See [usage/results](PROJECT_MEMORY_INTEGRATION.md),
[frozen protocol](PROJECT_MEMORY_INTEGRATION_PROTOCOL.md),
[record](records/project-memory-integration-results.json), [audit](records/project-memory-integration-audit.json).

Fresh24-case/48-generation comparison stopped after3 complete outputs during the
fourth generation. System-wide swap growth156.12MiB exceeded128MiB guard; MLX
peak1.986GiB/RSS1.213GiB. Snapshot `project-memory-20260930T122343744008Z` preserved.
One raw error was fixed by memory, but another memory query confused valid time
with knowledge time. No overall improvement/reliability claim;45 outputs missing
(one interrupted,44 unattempted). No retry, prompt tuning or relaxed resource cap.

37 focused tests pass. CPU audit verifies14 source files,2 data files,3 recorded
generations/results and2 calls; on-disk model hashes unchanged. No full-suite or
model-retention claim. No training, downloads of models/data, commits, pushes,
default changes or reserved-test access. No running jobs.

Next concrete task: inspect memory availability and record a separate continuation
plan for only45 incomplete slots, retaining completed outputs and all frozen
prompts/data/weights/scoring/limits. Document the interrupted attempt; do not
silently rerun completed cases or train on failures. Integration remains opt-in.

## Previous stopping point: project-memory prototype

User selected the new memory pathway. Built a separate deterministic project
notebook with validity dates, knowledge cutoffs, explicit corrections, unresolved
conflicts, unknown answers and source references. See [lesson and usage](PROJECT_MEMORY.md).
`project_memory.py` owns the rules; `scripts/query_project_memory.py` is a read-only
CLI; `examples/project-memory/notebook.json` contains six fictional claims.
No natural-language extraction, model integration or learned-memory claim.

Verification: 12 new contract/CLI tests pass under system Python and repository
Python; 10 existing history tests pass under repository Python. CLI tests verify
Leo versus Maya for current versus historical knowledge and unchanged input bytes.
This is 22 focused passing tests, not a full-suite run or model evaluation.
No training, inference, downloads, default changes, commits or pushes.

Next concrete task: predeclare a fresh question set for raw-notes versus memory-tool
model comparison, measuring answers, citations, conflict recognition and invented
facts separately. Explain and invite a prediction before inference. Existing
reserved tests stay untouched; do not use their failures as training examples.

## Previous stopping point: explicit modes completed; useful on complete requests

[Results](EXPLICIT_MODES_RESULTS.md), [protocol](EXPLICIT_MODES_PROTOCOL.md),
[usage](EXPLICIT_MODES_USAGE.md), [metrics](records/explicit-modes-results.json).
Implemented caller-selected ordinary/tool modes with calculator/history selection,
original ordinary answers, trained tool proposals, strict checks and exact host
rendering. No autonomous router, training, weight merge or default replacement.

Fresh results: original17/40, trained31/40, explicit33/40. Explicit complete
requests32/32 (8arithmetic,16history,8copy), ambiguous requests1/8. Two net fixes
without new fresh regressions versus trained loop. All72legacy outputs identical
to original:64/64extraction,6/6objective and two prose probes. Specialist proposals
identical to trained first generations32/32; gains are caller/host behavior.

Seven ambiguity failures: four invalid proposals blocked, one undeclared entity
blocked, two wrong current-time queries when past step was unspecified. No host
missing-field clarification activated in this suite. Schema validity cannot
recognize invented arguments. Full acceptance fails total/ambiguity thresholds;
complete/gain/preservation gates pass. Keep useful complete-task mode opt-in.

114tests pass. Audit336cases/367generations/58tool calls/27files; all16history labels
independently checked before inference, no label corrections. Explicit fresh time
34.8s versus trained51.8s. Explicit peak1.800GiBMLX; all arms<2.000GiBMLX,zero swap.
Three serial runs complete. No pending jobs,commits,pushes,weight changes or original
reserved-test access. Ignored data/weights remain local and need separate backup.

Next concrete task,if authorized: structured caller fields for calculation operation,
history entity and current/after/before time choice; measure missing-field handling
on fresh requests. Distinguish host validation from learned ambiguity resolution.
Do not start another training candidate or recycle heldout failures into training.

## Previous stopping point: combined frozen adapters evaluated and rejected

[Results](COMBINED_TOOLS_RESULTS.md),[protocol](COMBINED_TOOLS_PROTOCOL.md),
[usage](COMBINED_TOOLS_USAGE.md),[corrected metrics](records/combined-tools-results.json).
Built original-adapter router -> trained-adapter tool call -> exact host renderer,
with one shared base and verified adapter switching. No training or weight merging.

Corrected40-case scores: original22,trained31,combined18. Combined routing15/40,
only one calculator call,zero history calls. New router prompt caused guessing,
unnecessary clarification and native-thinking failures. Reject replacement;default
unchanged. Legacy endpoints explicitly use original:64/64extraction,6/6objective,
and two prose outputs all match original exactly. This is endpoint preservation,
not proof of arbitrary automatic routing. Combined clarification6/8vs5/8original.

Audit caught three new holder-label errors (`held` versus person value). Corrected
labels/rescored saved outputs; no reruns or prompt changes. Raw run records retain
old counts; use corrected summary above. Renderer now supports held status,with
unit/integration tests; held path was never reached in GPU comparison. Metadata
pre-generation-error guard fixed; recorded comparisons unaffected.101tests pass;
audit336cases/370generations/34calls/19files and72identical legacy outputs. Peak
1.939GiBMLX/1.323GiBRSS,zero new swap. All three serial runs complete; no pending
jobs,commits,pushes,default changes or original reserved-test access.

Next concrete task,if authorized: compare caller-selected ordinary/tool modes with
structured missing-field validation and exact host rendering on fresh cases.
Label this as host-controlled routing,not learned model autonomy. Offline replay
of saved trained calls yields22/24tool-task answers versus21/24model-rendered;
that diagnostic bypasses routing and is not an end-to-end result.

## Previous stopping point: paired tool-use experiment completed

[Results](TOOL_LEARNING_RESULTS.md),[protocol](TOOL_LEARNING_PROTOCOL.md),
[usage](TOOL_LEARNING_USAGE.md),[metrics](records/tool-learning-results.json).
Built prompt-only tool loop and separate LoRA branch from accepted direct-event
adapter. Model chooses calculator/history calls; strict host returns real results.
History fixtures are simulator-generated to isolate tool use, not neural ingestion.

Exact first calls2/16→15/16; history answers1/8→6/8; total22/32→23/32. Clarification
5/8→1/8, extraction64/64→63/64, objective preservation6/6→5/6. Trained model confused
before/after step5, ignored explicit unheld result, overcalled on ambiguity, answered
17+26as17,and truncated west room. REJECT replacement; original default unchanged.
Both prose probes retained basic situations, but trained prose was awkward/repetitive.

352examples/88updates/372s,1,605,632LoRA parameters updated; base unchanged and saved
adapter reload verified. Peak2.475GiBMLX/1.430GiBRSS,zero new swap.87CPU tests pass.
Audit passed61data files/208cases/232generations/24replayed tool calls. Training:
`runs/tool-learning-pilot-20260929T140815Z/adapter`; evaluations have timestamped
`tool-learning-baseline-*` and `tool-learning-trained-*` snapshots. No pending jobs,
commits,pushes,weight merge,final-suite access or automatic further candidate.

Next concrete task,if authorized: a fresh interface-only comparison of structured
missing-field selection and compact tool results with host-rendered exact values.
Keep host guarantees distinct from model learning. Do not train on current heldout
failures or replace the accepted adapter. Ignored weights/data still need backup.

## Previous stopping point: three independent additions completed

[Results](INDEPENDENT_TRACKER_RESULTS.md),[frozen protocol](INDEPENDENT_TRACKER_PROTOCOL.md),
[usage](INDEPENDENT_TRACKER_USAGE.md),[metrics](records/independent-tracker-results.json).
Built entity-token constraints,separate copying adapter,and read-only historical
queries. Original adapter/defaultCLI/journals unchanged. No combined model arm.

Paired fresh event accuracy:baseline95/96,constrained95/96,copy96/96. Constraints
improved schema validity95→96but chose a wrong person on the difficult event.
All arms64/64retention and4/4exact stories. Copy improved one event,but preservation
fell6/6→4/6 (wrong multiplication and sorting);glove prose also reversed agency.
REJECT copy as replacement. Two-net-fix gain gate cannot pass with onlyonebaseline
error;no post-hoc test replacement. Constraints remain explicit experimental option.

History tool supports at_step,before_step and previous distinct known holder,
validates journal prefixes,returns event references,and never loads a model or
writes the journal. Host-bound API prevents model-selected file paths. CLI demos
passed;101tests pass;744recorded model generations/data/source hashes audited.
Matched baseline/constrained reasoning prefixes248/248identical.

Copy pilot136updates/544examples,297s,1.467GiBpeak;frozen base unchanged,adapter changed
and reload exact. Comparison peak1.195GiB,RSS1.322GiB,no new swap. Initial constraint
MLX API/EOS-prefetch defects fixed;zero-scored-case failed run preserved;compatibility
run completed same frozen suite. No unrequested training candidate or sweep.

No pending jobs,commits,pushes,weight merge or original reserved-test access. All
local;ignored artifacts need separate backup. Next concrete task,if authorized:
address fine-tuning preservation with a fresh frozen protocol before another
copying run. Keep failed evaluation outputs out of automatic training export.

## Earlier stopping point: five-step tracker expansion executed

[Results](TRACKER_EXPANSION_RESULTS.md),[protocol](TRACKER_EXPANSION_PROTOCOL.md),
[CLI usage](TRACKER_SERVICE.md),[verified metrics](records/tracker-expansion-results.json).
Implemented serially: strict task/event contracts;streaming100-event capacity;
typed location/holder queries with evidence;atomic resumable journals;local CLI.
Weights stayed frozen.86tests pass,802raw generations/hashes independently audited.

Scale:12/12executions (six stories,two seeds),680/680events,up to100events with
6people,8objects,5rooms. Fresh CLI acceptance:1/4stories complete. Three fail on
`Belan moves to the front den.` becoming target `den`. Guard rejects it;no wrong
state update. Retention64/64. Resume equivalence2/2,but only1/2completed (the other
faithfully reproduced its original extraction failure). Successful completed replay
needs no model. Broader reliability gate FAILED;retain old narrow adapter status.

Acceptance harness tried to replay a terminal failed journal and stopped correctly
at the CLI boundary. Failed run preserved;separate completion ran only previously
unexecuted second resume and retention checks. No model retries,new training or
replacement acceptance cases. Peak active1.225GiB,RSS1.321GiB,no new swap.

No pending jobs,commits,pushes,weight merges or reserved-final access. All local;
ignored data/weights/journals need separate backup. Next concrete task,if authorized:
target exact copying of compound entity names under a fresh protocol,without silent
name repair or training on these evaluated outputs. More context/memory is not the
observed blocker in this suite. See results for limits and immutable run IDs.

## Earlier stopping point: all three direct-event improvements completed

[Results](DIRECT_EVENTS_RESULTS.md), [frozen protocol](DIRECT_EVENTS_PROTOCOL.md),
[verified metrics](records/direct-events-results.json). Direct action/subject/target
JSON and rejection-only sentence validation are implemented. Parent development
28/32 triggered the approved adapter pilot. Fresh72updates/288examples finished
in141s,changing1,605,632LoRA parameters while the original four-bit Qwen3-1.7B base
remained unchanged. Saved adapter tensors reloaded exactly.

Paired heldout events: parent60/64,adapter64/64 (4fixes,0regressions). Paired stories:
parent6/20,adapter20/20 with all165events correct (14fixes,0regressions). Both6/6
objective preservation;two prose outputs each showed no obvious degradation in
manual unblinded review. All predeclared gates passed. Keep the adapter candidate
for this controlled-grammar workflow; do not replace the general-purpose parent.

Adapter `runs/direct-events-pilot-20260928T192203Z/adapter`. Training peak1.385GiB,
evaluation peak1.286GiB,max RSS1.427GiB,no new swap.66 relevant tests pass;hashes and
scores independently checked,including442raw generations;303documentation links
resolve. No pending jobs,commit,push,merge or further run.
Local ignored data/weights are not Git-backed. Reserved final/confirmation untouched.

Limits: four exact sentence forms,known event types,new extraction entity vocabulary,
20short stories,one training seed and a tiny preservation suite. Validator is a
deterministic parser; final room is computed by the simulator from model events.
No silent corrections. This is measured extraction improvement,not proof of general
reasoning or broad language preservation. Original parent and failed adapters remain.

Next concrete task: freeze this candidate and,if authorized,run a separate longer-
story/more-entity stress suite without retraining or changing these evaluation sets.

## Earlier stopping point: fresh4096-token full-story validation completed

[Results](NATIVE_TRACKER_4K_RESULTS.md),[protocol](NATIVE_TRACKER_4K_PROTOCOL.md),
[metrics/mismatches](records/native-tracker-4k-v1-results.json).20fresh stories:
18/20correct final rooms,but12/20exact full event sequences.154/163accepted events
correct,165scheduled. No token-limit failures. One completed wrong final room,
one no-matching-event stop after earlier wrong state. Six correct final answers
hid other world-state errors. Combined18/20gate failed;do not promote.

Run `native-tracker-4k-20260928T184753Z`,1173.09s,median6665tokens/58.826s per story,
active1.591GiB,RSS1.320GiB,no swap.37 tests pass;all scores/hashes verified. Original
parent unchanged,no training,reserved-test access,pending jobs or follow-up run.
These stories differ from prior2048set;18/20vs10/20is descriptive,not paired.

Next concrete task:target event-field fidelity (action/person/object/room),using
recorded mismatches to choose an extraction change. No further budget increase
is justified by this run's failure types. Preserve fresh-evaluation boundaries;
current workflow improves answers but still corrupts state. Local/uncommitted.

## Earlier stopping point: 4096-token timeout diagnosis completed

[Results](TRACKER_BUDGET_RESULTS.md),[protocol](TRACKER_BUDGET_PROTOCOL.md),
[metrics](records/tracker-budget-diagnostic-v1-results.json). Replayed exactly8
native-mode timed-out event decisions,changing2048→4096tokens. All8 finished,
6correct,2wrong-room choices. All8 retained exact original output prefix;correct
options present. Median2551.5tokens,total22.868s,extra time after2048=4.821s.
≥5/8 diagnostic gate passed. These are isolated decisions;whole-story result
remains10/20,not16/20. No full-story repair or generalization claim.

Run `tracker-budget-20260928T183940Z`,192.48s,active1.587GiB,RSS1.324GiB,no swap.
Hashes/template checks passed. No weight changes,reserved-test access,pending
GPU jobs,promotion or automatic follow-up. Local/uncommitted.

Next concrete task: fresh full-story native-mode validation with4096tokens/event,
adequate context/total-story budget,and strict event/final-answer checks. Memory
is not the measured blocker. Do not assume larger budget repairs semantic errors.

## Earlier stopping point: native-thinking full-story pilot completed

[Results](NATIVE_TRACKER_RESULTS.md),[protocol](NATIVE_TRACKER_PROTOCOL.md),
[metrics](records/native-tracker-v1-results.json).20 fresh stories,40 paired
workflows with identical sampling/budgets. Nonthinking0/20;thinking10/20 correct
final answers AND exact full event sequences.10 fixes,no regressions. Thinking
103/107 accepted events correct,out of165 scheduled;do not hide unprocessed events.
Remaining10 stories:8response-length stops,1wrong completed story,1false abstention.
Six timeouts on place,one move,one drop. Failed18/20 reliability gate;do not promote.

Run `native-tracker-20260928T182148Z`,826.41s,active1.598GiB,RSS1.319GiB,no new swap.
Thinking median4365tokens/38.618s per scheduled story.36 focused tests pass;
all40 scores and event fidelity independently verified. No weight changes,
reserved-test access,pending GPU jobs or automatic follow-up. Local/uncommitted.

Next concrete task: investigate bounded completion of placement choices and
remaining semantic errors before more training. Preserve native-mode success;
do not assume larger budgets or repeating rejected stopping fine-tunes will help.
Current host-managed tracker is improved but not reliably deployable.

## Earlier stopping point: inference-mode cause identified on replay

[Diagnosis](TRACKER_DIAGNOSTIC_RESULTS.md),
[metrics](records/tracker-model-diagnostic-v1-results.json). Replayed identical
first-event prompts from8 guided stories. Nonthinking greedy1/8;nonthinking sampled
1/8;thinking with matched sampling8/8. All modes allowed2048tokens,no truncation.
Greedy exactly reproduced8/8 previous outputs. Tokenizer/source hashes and16
prompt-ID/template checks passed. Earlier failures cannot establish inability to
interpret events:those workflows explicitly disabled thinking.

This is replay diagnosis of8 movement sentences,not a fresh/full-story benchmark.
Median thinking594.5tokens/5.329s versus nonthinking7tokens/~0.4s. Run
`tracker-diagnostic-20260928T180812Z`,46.82s,active1.598GiB,RSS1.320GiB,no new swap.
No weights changed,reserved-test access or pending GPU jobs. Local/uncommitted.

Next concrete task: fresh full-story guided evaluation with native thinking,
adequate response budgets and final JSON extraction after the native closing
thinking delimiter. Score move/place/pickup/drop event fidelity separately from
final answers. Do not retain32token cap or claim8/8 proves reliable tracking.

## Earlier stopping point: host-managed tracker built; interpreter still fails

[Results](GUIDED_TRACKER_RESULTS.md),[protocol](GUIDED_TRACKER_PROTOCOL.md),
[metrics](records/guided-tracker-v1-results.json). `scripts/guided_tracker.py`
initializes entities in code,asks model for one legal event choice per sentence,
validates/applies selected events,reads final simulator location. Public input
rejects reference labels/events. No silent parsing repair or oracle fallback.

20 fresh stories,40 matched episodes:generic tracker-only4/20,guided0/20. All20
initialized;all stopped on invalid choices. Only9/25 accepted event choices were
semantically correct;165 story events total. Initialization fixed by code,model
interpretation remains unreliable. Do not claim successful tracking or promote.
32 focused tests pass. Run `guided-tracker-20260928T180011Z`,62.41s,active1.772GiB,
RSS1.319GiB,no new swap. No weights changed,reserved-test access or pending jobs.

Next concrete task: verify a task-appropriate interpreter baseline independently,
including native thinking mode or another validated interpreter,before more
training/prompt tweaks. Constrained decoding removes formatting errors only;
event fidelity remains a separate problem. No follow-up launched. Local/uncommitted.

## Earlier stopping point: tracker contract clarified; model use still fails

[Interface results](TRACKING_INTERFACE_RESULTS.md),
[protocol](TRACKING_INTERFACE_PROTOCOL.md),[metrics](records/tracking-interface-v2-results.json).
Expanded world_state catalog with explicit initialization, event rules and an
executable example. Engine unchanged; tracker-only comparison on20 fresh stories
(40 episodes): original3/20,revised3/20,zero successful tool calls in either arm.
Two fixes/two regressions; revised descriptions cost more tokens/time. Model skips
initialization and can copy example entities. Do not claim autonomous use fixed.

29 tests pass; direct structured-event replay20/20 through public wrapper. Run
`tracking-interface-20260928T175453Z`,62.66s,active1.765GiB,RSS1.321GiB,no new swap.
No weights changed,reserved-test access,pending GPU jobs or promotion. Candidate
catalog is available in source, not a validated accuracy improvement. Local and
uncommitted; earlier frozen runs/protocols remain unchanged.

Next concrete task: host-managed initialization and a narrow event-extraction
workflow, validating each step before advancement. Never substitute ground-truth
events for model extraction and call it learned behavior. Not yet implemented.

## Earlier stopping point: fresh tool comparison completed

[Results and interpretation](TOOL_COMPARISON_RESULTS.md),
[frozen protocol](TOOL_COMPARISON.md), [metrics](records/tool-comparison-v1-results.json).
60 fresh development tasks,140 episodes,original four-bit Qwen3-1.7B parent,
nonthinking greedy JSON interface. Arithmetic alone0/20→tools20/20; tracking5→0;
routes0→0; checker-only4/20 but zero verified correct final repairs. Only calculator
passed the predeclared integration gate. Route zeros include protocol failures;
they are not a pure reasoning score. Tracking never selected world_state.
One checker accepted a model-altered graph: tool success alone is insufficient.

Run `tool-comparison-20260928T174628Z`,209.1s,peak active1.760GiB,RSS1.319GiB,
zero new swap.22 focused tests pass; hashes/scoring verified. No weights changed,
reserved-test access, pending GPU jobs or automatic follow-up training. Local,
uncommitted. Preserve frozen protocol, data and run; do not rerun record names.

Next concrete task: improve the tool contract (typed examples, task-specific tool
menu, canonical host-bound graph inputs), then use separate fresh cases to test it.
Keep calculator as a useful candidate; do not promote generic tool use or claim
reliable self-correction. No workbench integration or new adapter authorized by
these results alone; the completed work here is the requested bounded comparison.

## Earlier stopping point: six local tools implemented

[Tool guide and limitations](MODEL_TOOLS.md). Calculator, persistent scratchpad,
world-state simulator, route checker/solver, document search and failure collector
share a strict JSON interface. Operator-only review/export excludes nontraining
prompts by exact hash within the same database; group/paraphrase leakage still
needs a separate audit. No weights changed and no training launched.

18 focused tests pass; nine CLI demo requests exercised all six tools. Original
Qwen3-1.7B parent ran four integration cases twice, before/after clarifying route
arguments. Revised run: calculators2/2 and route solver successful; checker/repair
failed on malformed JSON. Initial checker rejected a path but model returned it
anyway. These are development integration examples, not generalization evidence.
Peak active across runs1.623GiB; peak RSS1.319GiB; no new swap. All traces preserved.
No pending GPU job, confirmation or original final-test access. Local/uncommitted.

Next concrete task: evaluate the frozen tool interface on fresh tasks, scoring
selection, argument validity and response handling separately; distinguish solver
answers from checker-driven model repairs. Do not call the latter reliable yet.

## Earlier stopping point: verified-stopping adapter rejected

[Protocol/results](QWEN_STOPPING.md), [decision](records/qwen-stopping-development-decision.json),
[training examples](QWEN_STOPPING_TRAINING_SAMPLES.md),
[final-answer excerpts](QWEN_STOPPING_DEVELOPMENT_SAMPLES.md).
24 fresh parent teacher traces,22correct final answers;12 native reasoning prefixes
passed a manual step/boundary audit.56 training examples:12STOP,12CONTINUE,32prose.
Train only closing/next64/prose targets; native prefix is context. Fresh parent
QLoRA,42updates/three passes,148.3s. Peak active2.543GiB,RSS1.429GiB,no new swap.
Base tensors unchanged; adapter changed and reloaded exactly.23 focused tests pass.

Original24 correct21→22; harder24 correct22→21. Combined43/48 unchanged. Two old
unfinished cases repaired, one old correct case regressed; harder one fix/two
regressions. Unfinished original3→1, harder1→2. Matched-correct median tokens grew
4.7% on harder cases and4.2% on original cases. Prose5→4/8 (small unblinded review).
Failed preservation, harder accuracy and efficiency gates. Reject; keep parent.

Training-context probe: STOP target NLL5.1499→1.4179, CONTINUE0.1918→0.2063.
Learning supplied completions did not yield reliable independent stopping. Small
pilot cannot isolate the cause. No confirmation48 or original final-test access;
no promotion, RL, automatic sweep, pending GPU jobs or unreviewed final outputs.
Adapter preserved at `runs/qwen-stopping-pilot-20260928T132657Z/adapter`.

Next concrete task: design and audit fresh model-attempt data with programmatic
correctness/completion labels and a new held-out set, before considering any
reward-based updates. Do not repeat this small supervised recipe or assume RL
will work. No further run launched. Everything remains local and uncommitted.

## Earlier stopping point: concise-reasoning adapter rejected

[Protocol/results](QWEN_CONCISE_REASONING.md), [decision](records/qwen-concise-development-decision.json),
[all compared final answers](QWEN_CONCISE_DEVELOPMENT_SAMPLES.md).
User approved addressing repeated checking. Trained one4-bit Qwen3-1.7B QLoRA
adapter:448examples,112updates,rank8 q/v,1,605,632trainable parameters,211.7seconds.
Base tensor fingerprint unchanged; adapter changed and reloaded correctly.
Peak training active1.590GiB,RSS1.429GiB,no new system swap.18 focused tests pass.

Harder24 semantic accuracy22→15 (strict21→15): arithmetic8→6,planning7→1,
tracking7→8, each /8. Original24 accuracy21→20: two unfinished cases fixed,
three previously correct answers regressed. All unfinished answers eliminated.
Matched-correct new-case median tokens1390.5→54.5 (96.1% reduction), but accuracy
loss fails acceptance. Manual prose5/8→5/8, still weak; all outputs reviewed.

Reject candidate; preserve parent and failed adapter. No confirmation48 access,
original final-test access, promotion, automatic sweep or jobs pending. The adapter
is in `runs/qwen-concise-pilot-20260928T124953Z/adapter`. Local/uncommitted.
Next concrete task: design and audit a stopping-only curriculum retaining the
parent's verified successful intermediate reasoning, with varied lengths and an
accuracy-preservation gate. Do not continue this aggressively compressed adapter.
No claim that this proposed next experiment will succeed.

## Earlier stopping point: small thinking model baseline completed

[Qwen results/protocol](QWEN_REASONING.md), [48 final answers](QWEN_REASONING_SAMPLES.md),
[decision](records/qwen-reasoning-decision.json). Same Qwen3-1.7B local4-bit weights,
thinking on/off,24 tasks,4096-token cap: semantic16→21/24 (strict12→21). Tracking
3→8/8; arithmetic7→7/8; planning6→6/8. Six fixes/one regression. Three unfinished
thinking responses; all completed thinking answers correct. Single seed/small
synthetic suite; no broad-language or faithful-reasoning proof.

FP16 thinking first stopped on145.56MiB system-wide swap growth despite4.382GiB
driver; preserved failure, not OOM or complete comparison. One controlled MLX4-bit
conversion of pinned source solved local resource fit. Peak active+cache1.617GiB,
RSS1.320GiB,no new swap.24-case generation27.1s direct versus377.6s thinking.
Initial1536-token thinking run had10 unfinished;4096 had3. All48 token prefixes
exactly reproduced, no best-of retry selection. Nine generator/scorer tests pass.

2,400 independently checked candidate training examples,24 development cases,
48 reserved confirmation cases,8 unused retention prompts. No training/RL updates.
Training deferred: baseline21/24 leaves3 failures, cannot meet predeclared4-answer
adapter gain gate; candidate training tasks are easier. Next concrete task:
predeclare a harder useful evaluation and concise-reasoning objective before
training. Do not simply launch the prepared easier curriculum or lower the gate.
No GPU jobs/reviews pending. Existing checkpoints/original final test untouched.

Source model: `data/qwen3-reasoning-v1`; local quantized derivative:
`data/qwen3-reasoning-mlx4-v1`. Runtime isolated: `uv run --no-project --python 3.10`,mlx-lm0.28.3,mlx0.29.3,transformers4.51.3.
`eval_qwen_mlx.py`/`run_qwen_mlx_baseline.py` are inference-only; reports in qwen
records/runs, not yet integrated into the existing story workbench UI. Local and
uncommitted. Commands and no-overwrite policy in guide.

## Earlier stopping point: local tracking workbench built

[Workbench guide](TRACKING_WORKBENCH.md),
[integration record](records/tracking-workbench-integration.json).
`scripts/tracking_workbench.py` provides sequential batch comparisons, offline
HTML reports and typed-action checks. `workbench/viewer.html` provides search,
family/result filters, event/state replay, raw-versus-fallback display and manual
review editing/export. Preview: `runs/workbench-preview/index.html`, served on
127.0.0.1:8876 during this session. Restart command is in the guide.

20 focused tests pass. Four live generations on two known cases exactly match
frozen confirmation, including a fix and a regression; all reviewed in integration
record. Peak driver 4.411 GiB, no positive swap growth. Browser import, filtering,
replay, review editing and desktop/mobile layout verified, no console errors.
Added opt-in `parent-1.7b` writer for baseline comparisons; existing defaults intact.
No training, checkpoint changes or original final-test access. Local uncommitted
changes; completed runs preserved. No pending GPU jobs or generation reviews.

Next concrete task: use the workbench to define a small, new structured-story
capability evaluation before deciding on further training. The viewer is not a
natural-language verifier, and canonical rejection is not necessarily semantic
failure. New batches run via CLI, not browser controls. Review edits must be
exported to persist. No automatic training loop added.

## Earlier stopping point: optional confirmed1.7B writer integrated

[Usage and runnable commands](TRACKED_WRITER_USAGE.md),
[3 live integration checks](records/tracked-writer-integration.json).
`scripts/write_tracked_story.py --writer plan-1.7b` selects confirmed adapter;
default remains `small` with existing checkpoint/prompt policy. Larger uses legacy
prompt by default,FP16 base,verified adapter and confirmation hashes. Every8-token
cache cleanup/memory checks apply. Original validator and fallback unchanged.

Output preserves raw draft and attributed delivery; adds writer/model/base precision,
memory and truncation metadata. Real accepted locket retrieval source=model; wrong
self-return of ukulele becomes correct storage with source=deterministic_fallback.
Both larger examples exactly match saved confirmation;default exactly reproduces
prior legacy evaluation. All3 outputs reviewed.9 guard tests,compilation/help pass.
Maximum driver4.377GiB,zero swap growth. No jobs/reviews/training/default changes.
No commits/pushes; original final test and prior snapshots untouched.

Next concrete task: try the opt-in writer on user-chosen structured stories and
inspect raw-versus-delivered output before deciding whether any new capability or
training is needed. Closed grammar still rejects valid paraphrases; this integration
does not claim arbitrary-language verification or independent learned tracking.

## Earlier stopping point: frozen adapter passed fresh confirmation

User clarified fresh testing, not further training. [Results](PLAN_SFT_CONFIRMATION.md),
[80 reviewed generations](PLAN_SFT_CONFIRMATION_SAMPLES.md),
[decision](records/plan-confirmation-decision.json),
[confirmed candidate](records/plan-confirmation-candidate.json). Same exact160-update
adapter and original parent,32 fresh paired tasks/all changed wording plus8 new prose
prompts. No weight updates; original final test remains closed.

Full-plan16→28/32; both branches3→13/16; prose6→6/8. Family scores supply5→8/8,
location4→8/8,ownership5→7/8,tools2→5/8.13 repairs,1 regression. Four remaining errors:
self-return instead of storage; incomplete or shared chisel equipment; extra paintbrush
return-to-table action. Original pilot remains separate27/32 result; do not combine
as independent training seeds. All80 outputs reviewed, no pending jobs/reviews.

Canonical guard0→19/32;9 semantically valid adapter outputs rejected by narrow grammar.
No fallback credit. Prose consistency permits odd but noncontradictory additions;
several pass-rated outputs are stylistically weak. Two clear errors remain (premature
kite flight, flour/table contradiction). Small single unblinded evaluation, not broad
language proof or autonomous tracking: both models receive verified facts/plans.

Parent/adapter driver peaks4.530/4.476GiB,zero swap growth,90.8/76.6s. Inference
weights and candidate artifact unchanged; source/data/output hashes verified.9 tracker
tests and compilation pass. No training/default change/commits/pushes.
Next concrete task: expose confirmed1.7B adapter as an opt-in tracked writer with
explicit model/fallback attribution; preserve validation and existing defaults until
that integration is tested. No automatic additional training or prompt sweep.

## Earlier stopping point:1.7B verified-plan adapter passed bounded pilot

[Protocol/results](PLAN_SFT.md), [80 reviewed outputs](PLAN_SFT_SAMPLES.md),
[decision](records/plan-sft-decision.json), [kept candidate](records/plan-sft-candidate.json).
Fresh original1.7B FP16 parent plus1,572,864 FP32 LoRA parameters,160 updates,
256 checked task examples/128 contrast pairs plus64 reviewed prose examples.
Training is supervised answer-only, not RL or independent learned tracking.

Reserved32 task cases: full-plan15→27/32; both branches correct3→12/16.
Familiar wording8→16/16; changed wording7→11/16. Prose6→7/8. Canonical guard0→26/32
is diagnostic only; manual semantic score27/32. All80 generations reviewed.
14 old failures repaired,2 previously correct supply cases regressed. Family scores:
supply7→6/8,location3→8/8,ownership4→8/8,tools1→5/8. All5 remaining failures in
changed-wording group. Eight prose checks do not establish broad language retention.
Single seed/small synthetic set with supplied gold plan; no autonomous-reasoning claim.

Smoke passed4.271GiB driver. Pilot353.1s,peak6.239GiB,zero swap growth. Base weights
unchanged,adapter changed,saved tensors equal live; fresh adapter evaluation passed.
Parent/adapter inference4.553/4.497GiB,zero swap. Hash verification,9 tracker tests,
compilation passed. No active jobs/reviews. No commits/pushes; original final test closed.
User predicted plan-following gain with prose preserved; bounded results support that,
with two task regressions. Keep candidate adapter; existing defaults unchanged.

Next concrete task: freeze this candidate and confirm on another independent set of
changed-wording supply/tool cases plus prose before integrating as preferred writer.
Do not train on this reserved set or queue automatic sweeps. Weights/data remain local
ignored assets; candidate record identifies exact adapter and result hashes.

## Earlier stopping point: memory reduction verified; critic comparison complete

[Results](CRITIC_WRITER_LOWMEM.md), [all48 reviewed outputs](CRITIC_WRITER_LOWMEM_SAMPLES.md),
[decision](records/critic-writer-lowmem-decision.json). User requested lower memory.
Implemented sampling and unused MPS cache cleanup every8 generated tokens, preserving
live model/KV tensors, FP16, prompts and192/96 token limits. Existing11GiB driver,
8GiB RSS,128MiB swap-growth guards retained. No quantization or training.

Matched smoke reduced peak driver8.826→4.459GiB with identical output tokens and
zero new swap. Full16 critics peaked4.542GiB,16 revisions4.214GiB, both zero new
swap, no truncation. First5 critiques exactly reproduce prior outputs; all completed
stage weight fingerprints unchanged. Nine tracker tests pass; scripts compile.

Quality unchanged: state-compatible10/16, readable13/16, full-plan8/16 before/after.
Zero repairs, zero damaged correct drafts. All16 critiques begin PASS;8 false approvals
against full-plan rubric. One mixed valid issue and3 feedbacks with false accusations.
15 revisions exactly reproduce draft; one only clarifies grape-juice wording. Frozen
quality gates fail; no critic pipeline/default promotion. All48 outputs reviewed.

Memory optimization is validated for this workload, not all models or sequence lengths.
No active jobs/reviews, no commits/pushes; original final test untouched. Next useful
step is reuse tested token-interval cleanup in future inference paths when needed;
do not spend more runs on this same-model critic loop without a changed hypothesis.
Keep deterministic validation/rendering for reliable supported tracking output.

## Earlier stopping point:11GiB critic retry stopped on swap growth

User explicitly authorized11GiB driver cap. [Protocol/outcome](CRITIC_WRITER_11GIB.md),
[all five reviews inspected](CRITIC_WRITER_11GIB_SAMPLES.md),
[decision](records/critic-writer-11gib-decision.json). Reused completed16 drafts,
unchanged cases/prompts/model. Critic stopped after5 at8.826GiB driver, below cap,
because system swap grew2223.31MiB (2.171GiB), exceeding retained128MiB guard.
Peak process RSS2.556GiB; these metrics must not be summed as independent pools.
No Metal OOM exception; our guard stopped the process. Sampled limits can overshoot
within a generation. Other system activity cannot be excluded from swap attribution.

Four correct approvals, then one false PASS on an incorrect bag-location draft.
Critic invented ownership and wrong-actor bag movement, missed actual contradiction,
and its error list conflicted with PASS. All five reviewed; first3 exactly reproduce
prior stopped run. No revisions, no overall repair-effectiveness conclusion.
No training/default changes, no active jobs or pending reviews; no further retries.
Manifest/artifact/dependency hashes verified; failed critic lacks post-run weight
fingerprint. Nine tracker tests pass; scripts compile. Original test unopened.

Next concrete task if continuing: define a lower-memory critic protocol (short verdict
and one specific error) and resource smoke before a full comparison. Do not raise
caps again or disable swap guard by default.11GiB has not been established as a
comfortable sustained budget for this workload. Keep deterministic verified output.

## Earlier stopping point: critic experiment stopped at memory limit

[Protocol/outcome](CRITIC_WRITER.md), [all generated text reviewed](CRITIC_WRITER_SAMPLES.md),
[decision](records/critic-writer-decision.json). User predicted some fixes but continued
unreliability. Attempted original1.7B FP16 writer→critic→revision on16 fresh entity
combinations under6GiB driver/8GiB RSS/128MiB swap-growth caps.

Initial draft stopped after12 at6.055GiB driver. One documented recovery cleared
unused MPS cache between generations:16 drafts completed, peak5.672GiB, first12
exactly reproduced. Critic then stopped after3 reviews at6.151GiB despite cleanup.
Zero swap growth in all stages. No revision, no efficacy comparison, no evidence
that critic fixes mistakes. Three reviews correctly approve already-correct drafts.
All generated outputs reviewed, including matching initial12. Completed draft scores:
state-compatible10/16, readable13/16, full-plan8/16; these are baseline only.

No training/default changes, no active jobs or pending review. Failed artifacts and
source snapshots preserved; completed draft before/after weights match. Failed stages
lack post-run weight fingerprints, so full-stage hash verification is unavailable.
Nine tracker tests pass; scripts compile. No commits/pushes; original final test closed.

Next concrete task, if continuing: investigate critic memory with a separately frozen,
short-output resource smoke test before another full comparison. Do not automatically
retry this experiment, raise caps, or claim criticism failed on quality. Existing
verified renderer remains the reliable bounded-output path.

## Earlier stopping point: larger writer comparison complete

[Protocol/results](LARGER_WRITER_COMPARISON.md), [reviewed samples](LARGER_WRITER_SAMPLES.md),
[decision](records/larger-writer-decision.json). Sixteen fresh entity combinations,
same familiar story templates, identical concise guidance and authored correct plans.
Latest adapted360M FP32 versus downloaded original1.7B FP16, separate processes.
State-compatible goal progress10→12/16; readable14→13/16; strict plan compliance3→6/16.
Partial progress counts for state compatibility, not full-plan success. All32 reviewed.
Frozen promotion gates fail; no default change or additional training. Size, adaptation,
and precision confounded; no general reasoning claim. Closed grammar accepts0 in both.
Driver peaks1.561/4.986GiB; no swap growth. Weight/manifest/artifact hashes verified;
9 tracker tests pass, scripts compile. No jobs or review pending; no commits/pushes.

Recommendation: use existing verified deterministic renderer for reliable bounded
tracking output; pause free-prose writer training. If richer wording is required,
next define permitted paraphrases and a validated output contract first. Otherwise
no further model work is needed for this narrow application. Original test unopened.

## Earlier stopping point: system prompt implementation and comparison complete

[Results](WRITER_SYSTEM_PROMPT.md),[decision](records/writer-prompt-decision.json),
[samples](WRITER_SYSTEM_PROMPT_SAMPLES.md). Runtime writer prompts now centralized in
`scripts/writer_prompts.py`. New model-backed `scripts/write_tracked_story.py` generates
from structured cases,uses native chat and verified latest paired2400 weights,then
returns raw draft plus attributed checked delivery. `ask_small_sft.py` also uses shared
prompts with an optional `--story-prompt` flag;old generic checkpoint/default unchanged.

Changed SYSTEM message only on16 existing guided cases,32 generations reviewed.
Concise→explicit: raw state-compatible10→2/16,readable11→3/16,plan compliance5→1/16.
Guard acceptance0→0/16. Longer prompt caused fragments and state errors. Failed
adoption gates;policy keeps concise legacy default,explicit remains opt-in.
All legacy completions reproduced exactly;same user messages/model/settings;weights
unchanged. Actual new CLI output matches evaluation. No active jobs/reviews/training.
Reused cases and unblinded review do not establish broad prompt superiority.

Next proposed direction remains richer verifiable output contract or existing stronger
writer comparison;no prompt sweep or further training queued. Default model selection,
old snapshots,original final test unchanged;no commits/pushes.

## Earlier stopping point: tracker-guided writer prototype fully evaluated

[Protocol/results](TRACKER_GUIDED_WRITER.md),[decision](records/tracker-writer-decision.json),
[review](records/tracker-writer-review.json),[samples](TRACKER_GUIDED_WRITER_SAMPLES.md).
Implemented deterministic structured-event tracker, planner, closed-grammar guard,
and verified fallback renderer in `scripts/tracker_guided_writer.py`. This is authored
code,not a learned tracker or arbitrary-prose verifier. Four supported event families.
Same latest frozen360M adapter tested16 fresh cases in story-only and state+plan arms.
All32 raw outputs and16 guided deliveries reviewed;9 tests pass;no weights updated.

Raw state-compatible8→10/16,readable8→11/16. Guided guard acceptance0/16;all16 final
outputs are deterministic fallback,all symbolically valid/readable. Strict grammar
also rejects10 semantically reasonable drafts. Thus raw+4 and model-usefulness gates
fail; correct final output is a deterministic-system result,not model improvement.
Memory peak1.532GiB,no swap growth;runtime56.5s. No jobs or reviews pending.

Runnable example: `python3 scripts/tracker_guided_writer.py examples/tracker-writer-case.json`
shows state,plan,fallback attribution and checked output. `--draft` checks supplied
text; it does not call a language model. Model comparison runner is guarded/completed.

Next proposed step: define a richer verifiable output contract or compare an existing
stronger writer under a new frozen test. No additional training/model promotion or
post-hoc grammar expansion. Natural-language event extraction remains out of scope.
Previous artifacts/default/original final test unchanged;no commits/pushes.

## Earlier stopping point: frozen training-fit diagnostic complete

[Diagnostic](SMALL_STATE_FIT.md),[decision](records/small-state-fit-decision.json),
[48 reviewed outputs](SMALL_STATE_FIT_SAMPLES.md). Latest pairs2400 checkpoint scores
24/24 sampled training pairs (48/48 branches),all48 completions exactly match targets.
Same checkpoint previously scores5/24 held-out pairs (20/48 branches). Every family
6/6 sampled training pairs. No weight updates;source/checkpoint/output hashes and
frozen inference verified. All new outputs reviewed;no pending jobs or reviews.

Conclusion: strong fit to sampled training patterns,poor transfer/overfitting to
narrow distribution. Does not establish literal memorization mechanism or general
reasoning. Sample is24 of256 training pairs. Held-out changes wording AND entities,
so this does not isolate the source of transfer failure. Existing failed prose
retention10→4/24 remains in effect;no model promotion or further training.

Next proposed step: tracker-guided writing prototype,using explicit validated state
before generation. A wording-only/entity-only diagnostic could isolate causes if
that is preferred, but neither follow-up is launched. Preserve default/checkpoints;
original final test unopened;no commits/pushes;ignored assets remain local.

## Earlier stopping point: paired experiment fully reviewed; quality gates fail

[Results](SMALL_STATE_PAIRS.md),[decision](records/small-state-pairs-decision.json),
[144 reviews](records/small-state-pairs-generation-review.json),[samples](SMALL_STATE_PAIRS_SAMPLES.md).
User explicitly requested completing tests rather than leaving review pending.
All2400 updates,528 evaluation outputs and144 generation reviews complete.
Training38.32min,evaluation6.37min,peak sampled driver2.735GiB,no swap growth.
Every pool row covered;four checkpoint hashes and frozen inference verified.

Starting→new: tracking117→128/128 (whole worlds24→32/32);instructions26→26/32;
composition21→29/32 (whole worlds0→6/8). Paired branches13→20/48 but BOTH-correct
pairs only4→5/24, below16 minimum and+8 gain. Ordinary coherent prose10→4/24,
failing retention. Single unblinded Codex review; baseline prose verified identical
to previous coverage outputs before reusing ratings. No independent/human claim.

This is a failed prose/paired-transfer experiment despite useful narrow tracking
results. No model-wide promotion,default unchanged,no new runs queued. Pipeline
completed_reviewed;no remaining generation review. Preserve checkpoints. Original
final test unopened;no commits/pushes;ignored weights remain local.

Next proposed task before more training: frozen comparison of paired training-format
prompts versus held-out wording to distinguish poor fit from transfer failure.
No new diagnostic or training started. Do not reflexively add more templates/updates.
Complete required reviews within the experiment rather than treating automated
structured scores as the final result.

## Earlier stopping point: coverage review complete; prose gates fail

[Results](SMALL_PROSE_COVERAGE.md), [decision](records/small-prose-coverage-decision.json),
[review](records/small-prose-coverage-story-review.json), [samples](SMALL_PROSE_COVERAGE_SAMPLES.md).
2400 FP32 updates completed in37.68min, evaluation3.71min. Full2560-row pool covered.
Peak sampled driver2.735GiB,no swap growth. Base unchanged,adapter changed;four
checkpoints,432 outputs and source/data/protocol hashes verified.

Fresh starting→coverage: tracking69→115/128,complete worlds1→22/32;
instructions25→27/32;interleaved composition15→21/32,complete worlds0→0/8.
All48 stories now reviewed: full coherence+premise6→10/24;required+6 and minimum12
both fail. Means and task retention pass. Single unblinded Codex review,not independent.

User authorized a seed repeat only if prose/retention pass: condition failed,
so no new run launched. Keep coverage2400 as an experimental tracking candidate;
default unchanged,do not promote as reliable prose. Pipeline status completed_reviewed.
No active training/evaluation or queued repeats;original final test unopened;
no commits/pushes. Ignored weights/checkpoints remain local,not Git-backed.

Next proposed task: design paired-state continuation supervision where a changed
fact changes the valid next action, using new examples and fresh evaluation.
No new training/data change implemented yet. This is a hypothesis; avoid repeating
the same longer template mix or using current test answers as training targets.

## Earlier stopping point: prose repair complete; stop this training branch

[Protocol/results](SMALL_PROSE_REPAIR.md), [decision](records/small-prose-repair-decision.json),
[samples](SMALL_PROSE_REPAIR_SAMPLES.md). One bounded400-update FP32 continuation
from prior1200 adapter completed in7.33min.32 reviewed prose templates with32 name
variants replaced weak natural targets; tracking/instruction retained. Fixed400 endpoint.
Training peak sampled driver2.735GiB,RSS1.154GiB,no swap growth. All new limits passed.
Base unchanged,adapter update/serialization verified; frozen evaluation432 outputs.

Fresh starting→repair: tracking61→70/128 (whole worlds1→2/32),instructions23→25/32,
composition15→16/32 (whole worlds0→0/8). Full prose3→4/16; original parent1/16.
Single unblinded Codex review, not independent. Prose means improve, but required
+4 full stories and absolute12/16 gates fail. Memory is sufficient at this scale;
this recipe failed to produce enough prose gain. Do not automatically extend, retry,
scale or launch RL. Old/default adapter unchanged; repair remains experimental.
No active jobs/queued runs, no commits/pushes. Original final test unopened.

Next concrete task, only if user chooses to continue: define one useful bounded
application and assess the existing stronger1.7B checkpoint against its acceptance
criteria before spending more training time. No new data/training sweep recommended.
Ignored parent weights and adapters remain local and need separate backup.

## Earlier stopping point: pretrained360M SFT complete; story regression blocks promotion

[Full results](SMALL_PRETRAINED_SFT.md), [decision](records/small-sft-fp32-decision.json),
[samples](SMALL_SFT_FP32_SAMPLES.md). All1200 FP32 updates completed in19.1min;
checkpoint1200 selected by development loss. Final evaluation and32-output story
review complete. Parent→adapter:tracking39→70/128,instructions3→25/32,composition
11→16/32. Complete tracking worlds only1/32;composition0/8. Stories full C+P6→4/16,
coherence1.375→1.000,premise1.6875→1.3125. Tracking/instruction gates pass,but story
retention and absolute prose quality fail. Do not promote as an overall better model.

Selected adapter `runs/small-sft-fp32-pilot-20260926T114704Z/adapter-1200/` remains
experimental. Base unchanged;adapter update,checkpoint hashes and frozen inference
verified. Peak sampled driver2.735GiB,swap decreased16MiB. Earlier failed FP16
attempts preserved. No active jobs or queued retries,no RL,commits or pushes.
Original specialist final test untouched. Ignore old active-run snapshots below.

Next proposed task: reviewed short-continuation targets that preserve objects/goals,
retain instruction examples,and fresh frozen evaluation before any further training.
Do not simply extend the same mix. Existing1.7B balanced tracking candidates remain
separate;ignored parent/checkpoint assets still need separate backup.

## Earlier: balanced query training confirmed; small architecture smoke complete

[Training comparison](SMOLLM2_QUERY_BALANCE.md): four matched80-update branches from
saved160-update adapters. First-only versus balanced questions on unchanged stories.
Fresh second-object accuracy26→55/64(seed42),29→55/64(seed43); first object60→63,
61→59/64. Total86→118/128 and90→114/128. Both seeds pass frozen gates, including
story retention(full C+P5→6/8 from starting checkpoints). Real limits: seed43
interleaved answers24→22/32; seed42 coherence mean1.875→1.750. Complete interleaved
worlds4/8 and2/8. Query-role coverage helped; general tracking is not solved.
Balanced240-update adapters are the new tracking candidates; old controls preserved.
[Run IDs/audit](records/smollm2-query-training-audit.json). Base unchanged; adapter
updates/serialization/fresh-process loading checked. Peak sampled driver5.230GiB,
no swap growth;1392 evaluation outputs. No active jobs or commits/pushes.

[Small architecture](SMOLLM2_STYLE_SMALL.md):19,666,560-parameter Llama-style model,
7layers,width384,6heads,SwiGLU,learned RMSNorm,RoPE,tied embeddings. Same local8192
vocabulary and existing prose corpus.16-update FP32 smoke changed weights, reduced
held-out NLL9.0823→6.8703 and reloaded correctly; this proves trainability only.
No teacher-generated data or copied pretrained weights. Architecture/distillation
clarification was unanswered; only architecture prototype feasibility was executed.

Next proposed task: matched~20M architecture comparison using same prose data,
token exposure,precision and optimizer recipe across two seeds, with loss and story
quality checks. No substantive architecture training queued. Original specialist
final test unopened; precision investigation deferred. Ignored weights need backup.

## Earlier: frozen stress checks completed


[Full results and next experiment](SMOLLM2_STRESS.md). Both160-update adapters
were checked serially for event order,4/8/16-event histories, then two active objects.
Order scores14→14/16 and16→15/16; length14→13→11/16 and16→14→15/16.
Interleaved two-object answers16/32 and22/32; complete worlds0/8 and1/8.
Errors already occur on the single-active8-event controls. All64 training stories
in both earlier packs query only the first-listed object: a verified coverage gap,
not proof of a single shortcut. Separate primary/secondary scores in the report.
No weights changed;352 answers checked; sampled driver≤4.299GiB, no swap growth.
Old evidence/checkpoints preserved; original final test unopened. No active jobs.

Next proposed step: matched training comparison of first-only versus balanced
object-query sampling on the same stories, with fresh frozen held-out groups and
tracking/story-retention checks. No new training queued. Do not claim general
tracking reliability from the earlier familiar-template confirmation.

## Earlier: three serial steps completed; continuation confirmed


[Protocol/results](SMOLLM2_NEXT_THREE.md), [decision](records/smollm2-continuation-decision.json),
[samples](SMOLLM2_CONTINUATION_SAMPLES.md).
1. Full fit diagnostic found new-contrast training43/64 and47/64 for revised80
   seeds42/43, with both only8/16 on two-object re-drop cases. Incomplete fit.
2. Both revised adapters received80 additional updates on unchanged data (160 total),
   with fresh optimizer/RNG/order; not exact resumes. Original1.71B weights frozen.
3. Fresh frozen64-question confirmation compares original/revised80/continued160:
   seed42 49→44→61/64; seed43 51→53→62/64. Complete pairs6→2→14/16 and5→8→14/16.
   Targeted answers19→18→29/32 and22→22→30/32. All frozen tracking gates pass both.
   Targeted training fit43→60/64,47→63/64. All remaining fresh errors two-object redrop.

Story full C+P6→5/8 for both, within preset tolerance but a real observed decline
on this small unblinded review. Confirmed as tracking candidates, not universally
better language models. Same short event templates; broader composition untested.

Saved continuation runs `smollm2-lora-extend-seed42-pilot-20260926T013831Z-1ef19d`
and `smollm2-lora-extend-seed43-pilot-20260926T014109Z-094e30`; adapters under each
`adapter/`.6.3MB local/ignored each; parent and all old checkpoints preserved.
Full fit/eval fingerprints unchanged; training base unchanged, adapter updates and
serialized tensors verified; confirmation loaded both saved adapters. Highest
sampled driver5.239GiB; resource caps respected. No active jobs/commits/pushes/lock
changes/default model replacement. Original specialist final test unopened.

Next: freeze both continued candidates and test longer mixed-event chains with
interleaved objects before more training. No new test/training queued. Broader
precision investigation remains deferred. Back up ignored adapters/weights separately.

## Earlier: revised LoRA data mix not confirmed


[Protocol/results](SMOLLM2_LORA_MIX.md), [comparison](records/smollm2-lora-mix-comparison.json).
Two matched80-update runs from parent, seeds42/43, replaced half original training
stories with varied drop/leave/pickup contrasts. Same64 stories/128 questions;
32 fresh evaluation stories/64 questions, split original/targeted structures.
Old→revised targeted answers22→20/32(seed42),24→25/32(seed43); complete targeted
pairs1→0/8 and2→2/8. Original-pattern answers27→22/32 and27→28/32. Total49→42/64
and51→53/64. Both targeted gain gates fail; no cherry-picked promotion.
Unchanged parent27/64 on these fresh cases. Broad-story full C+P6/8 stays6/8 for
both seeds, limited to8 unblinded cases. Original adapters remain current candidates.

Runs `smollm2-lora-mix-seed42-pilot-20260926T011538Z-54cbf7` and
`smollm2-lora-mix-seed43-pilot-20260926T012016Z-8ea65a` completed~254seconds each.
Smoke/finite gradients/base preservation/serialized tensors/fresh-process reloads
verified. Peak driver~5.2GiB, no swap growth. Token exposure~6% higher despite equal
updates/examples. Old artifacts/scorer/data intact; parent controls match across runs.
No active jobs, commits/pushes/default replacement/lock changes. Adapters ignored/local.
Original specialist final test unopened; broader precision investigation deferred.

Next: diagnose fit on new training contrasts versus held-out contrasts by event and
location/holder before changing data again or increasing training. Existing16-question
training probe covers retained examples only, so new-contrast training fit is unknown.
No extra diagnostic or training launched. Preserve both original and revised adapters.

## Earlier: second LoRA seed gives mixed confirmation


[Results](SMOLLM2_LORA.md), [seed43 samples](SMOLLM2_LORA_SEED43_SAMPLES.md),
[decision](records/smollm2-lora-seed43-decision.json).
Seed43 run `smollm2-lora-seed43-pilot-20260926T005602Z-b74034` completed80 updates.
Same data/scoring/budget as seed42; only initialization/dropout/shuffle seed differs.
Parent semantic19/32, seed42 28/32, seed43 27/32. Complete pairs1/8→5/8→3/8;
seed43 fails fixed>=4-pair gate, so full two-seed confirmation FAILS despite repeated
answer gains. Broad-story full C+P5/8→6/8→6/8; retention passes on8 unblinded cases.
Same-data replication measures seed variability, not an independent new test.

Both seeds err on basement→basin and one left-behind holder. Seed43 fixes two missed
pickups but introduces three other holder mistakes. All4 seed43 holder failures
assign a carrier to a loose object. Preserve both candidates and parent; no promotion.
Original1.71B weights unchanged,1.57M adapters changed; disk tensors/reload verified.
40/40 parent outputs exactly match seed42; old records/scorer/data hashes intact.
Driver4.979GiB,RSS3.076GiB(overlap), no swap growth,177.85seconds total. No active jobs.

Next: balanced data revision emphasizing varied drop/leave/pickup contrasts, mixed
with prior successful cases; freeze fresh held-out combinations before training,
keep80-update budget and retention checks. No further training or data changes queued.
Runner now accepts `--seed` and preserves distinct records; seed42 original records
remain unchanged. No commits/pushes/lock changes. Weights/adapters local and ignored.
Original specialist final test unopened; broader precision investigation deferred.

## Earlier: first SmolLM2 LoRA training pilot passed


[Protocol/results](SMOLLM2_LORA.md), [samples](SMOLLM2_LORA_SAMPLES.md),
[decision](records/smollm2-lora-decision.json).
Run `smollm2-lora-pilot-20260926T003455Z-029381`:80 updates, rank8 q/v adapters,
1,572,864 trainable parameters;1,711,376,384 original parameters unchanged.
64 training stories/128 questions;16 separate stories/32 questions, half unseen
entity vocabulary. Same event structures, not unfamiliar-wording generalization.
Semantic answers19→28/32; exact14→28/32; complete stories5→12/16; paired success1→5/8.
Fixed gain gate passes. Remaining errors: basement→basin and3 return-trip holders.
Broad-story full coherence+premise5→6/8; fixed retention gate passes, one unblinded
reviewer and only8 prompts. No proof of general-language or continuation-tracking gain.

Memory smoke passed; pilot188.08seconds including evaluation, peak sampled driver
4.989GiB, RSS3.548GiB(overlap), no swap growth. Finite gradients, changed adapters,
unchanged base, exact serialized tensors, fresh-process one-answer reload verified.
6.3MB adapter at `runs/smollm2-lora-pilot-20260926T003455Z-029381/adapter/` is ignored
and local. No active jobs, commits/pushes/default replacement/lock changes. Original
specialist final test unopened; broader precision investigation deferred.

Next: confirm fixed80-update recipe with a second training seed before scaling;
report both seeds, preserve this candidate and parent. Seed is currently hardcoded42;
parameterize in a new source/run without modifying finished snapshots. No second
run queued. Fresh test cases needed before future model selection.

## Earlier: fresh SmolLM2 tracking diagnostic complete


[Protocol/results](SMOLLM2_TRACKING.md), [samples](SMOLLM2_TRACKING_SAMPLES.md),
[decision](records/smollm2-tracking-decision.json).
Run `smollm2-tracking-20260926T002646Z-9476f7`:16 fresh stories /8 counterfactual
pairs, each tested with an answer and continuation (32 generations). No training.
Strict answers0/16 and pairs0/8; secondary correct room7/16, with missing/wrong
holders and six literal `room | nobody` answers. Format failure materially confounds
exact accuracy. Strict explicit-travel/pickup continuations2/16; failures include
wrong object locations and omitted travel. Different task from earlier story scores;
not a measured regression. Single unblinded continuation reviewer.
16 labels independently checked,32 cached replays match,0 no-cache argmax mismatches,
unchanged parameter fingerprints, no Metal error or swap growth. No active jobs.

Next: bounded LoRA memory feasibility/pilot, with separate location/holder scoring,
disjoint checked training examples, fresh held-out pairs and broad-story retention.
Not yet implemented or run; local training fit unproven. Preserve original weights
and keep these diagnostic cases evaluation-only. No commits/pushes/lock changes.
Original specialist final test unopened; precision investigation remains deferred.

## Earlier: stronger local Hugging Face reference evaluated


[Results/architecture](SMOLLM2_REFERENCE.md), [all samples](SMOLLM2_REFERENCE_SAMPLES.md),
[decision](records/smollm2-reference-decision.json). Run `smollm2-reference-20260926T001417Z-0116e7`.
Selected SmolLM2-1.7B-Instruct based on documented benchmarks, task fit and established
runtime after reviewing Qwen alternatives. Actual1,711,376,384 unique parameters,
native FP16 MPS, simple chat continuation instruction, same24 story beginnings.
No local training. User prediction: most stories consistent; supported only on this sample.

Newer full C+P11/16 vs52M6/16, older5/8 vs4/8. Newer G2/C1.6875/P1.875; repeated4grams0%.
Clear improvement passes; absolute12/16 target still FAILS. Outputs short (27.69 words
on newer subset), with3 prompt restatements. Same scores at60-word sensitivity view.
One unblinded reviewer, reused development cases, different chat interface/tokenizer/
precision and huge publisher training budget mean no architecture-only causal claim.

Comfortable for tested short-context inference on M2 Pro16GiB: median17.00tokens/s,
sampled driver4.893GiB, peak RSS3.539GiB (overlap; do not add), no swap growth.
24/24 cached argmax replays match; weights unchanged. No-cache teacher-forced audit
has3/882 argmax differences; exact no-cache replay NOT established.10 pinned files
verified. Initial metadata-serialization failure preserved with external failure
record because original error handler left stale running status; worker exited.
No active jobs, no default replacement, no lock changes. Original final test unopened.

Architecture:24 blocks,width2048,32Q/32KV heads,RMSNorm,RoPE,SwiGLU,dense Llama-style;
52M reference8 blocks,width512,16heads,LayerNorm,learned positions,GELU. Publisher
reports11T tokens plus SFT/DPO; our comparison is not a controlled architecture test.

Next proposed task: new frozen multi-event/counterfactual tracking cases on this
reference before fine-tuning, avoiding further tuning against these24 prompts.
No further download/training sweep queued. Precision investigation deferred.
Local/uncommitted; ignored data/weights need backup.

## Earlier: larger published reference evaluated


[Results](TINYSTORIES_LARGER_REFERENCE.md), [all samples](TINYSTORIES_LARGER_REFERENCE_SAMPLES.md),
[decision](records/tinystories-larger-reference-decision.json). Completed
`tinystories-larger-reference-20260926T000023Z-1288d6`. TinyStories-28M actually contains51,987,968 unique parameters,
compared with19,702,528 for the earlier reference. Same tokenizer files and24 prompts,
CPU FP32, greedy96 tokens. No training or custom model changes.

Newer full C+P6/16 versus3/16: passes predeclared improvement rule. Older4/8 versus5/8;
overall coherence1.0000 versus1.0417. Improvement is mixed, not a universal win.
Newer coherence.9375/premise1.375/repetition3.29%; absolute reliability still FAILS.
Sixty-word excerpts7/16 versus3/16; bear continuation adds unsupported cake location
later. Preserve primary96-token score. All stories rated by one unblinded reviewer;
publisher training provenance/overlap unknown, so no size-only causal claim.

24/24 cached/no-cache token replays; weights unchanged;16 legacy buffers verified;
pinned files and run hashes checked; five tokenizer files identical to earlier
reference. No loader failure; no dependency-lock changes or default replacement.
No active jobs; original specialist final test unopened. Local/uncommitted; weights ignored.

Next proposed task: bounded checked-continuation fine-tuning on52M with an unchanged
parent control, held-out combinations/orders, and older/newer broad-story retention.
Keep both parents; no further size sweep or training queued. Precision remains deferred.

## Earlier: published TinyStories reference evaluated


[Results](TINYSTORIES_REFERENCE.md), [all samples](TINYSTORIES_REFERENCE_SAMPLES.md),
[decision](records/tinystories-reference-decision.json). Completed `tinystories-reference-20260925T235112Z-973717`.
Published `roneneldan/TinyStories-8M`, pinned revision8612e3b15c66ffa94eaa6ee0de5c96edd2d630af,
actually has 19,702,528 unique parameters, approximately our larger model's size.
Native tokenizer, CPU FP32, 24 identical prompts, greedy 96 new tokens. No training.

Fresh coherence .8125/premise1.125, 3/16 full C+P, repeated4-grams4.17%; older
prompts5/8. Our individual models0–1/16 fresh. Reference better on this small sample
but FAILS fixed quality gate. All16 fresh 60-word excerpts keep the same rubric
scores. One unblinded reviewer, previously rated local outputs, different recipe/
tokenizer/exposure, unknown publisher training budget/overlap: no causal conclusion.

24/24 cached vs no-cache greedy token replays; before/after weights unchanged;
16 legacy buffers identical; all pinned artifact hashes verified. Initial failed
load preserved (shared output/input matrix stored once); corrected verified alias
loads strictly. No source snapshot overwritten, no dependency-lock changes, no
custom model defaults changed, no active jobs. Original specialist final test unopened.

Next proposed task: bounded supervised fine-tuning pilot on this reference using
checked actor/object/goal continuations, fresh held-out combinations/orders and
broad-story retention, with frozen controls. Prior custom-model curriculum failed
retention; no assumption this new baseline fixes it. No training queued. Precision
investigation remains deferred. Local/uncommitted; ignored weights need backup.

## Earlier: prose size comparison complete

[Protocol/results](PROSE_SCALE.md), [all 96 samples](PROSE_SCALE_SAMPLES.md),
[decision](records/prose-scale-decision.json). Run
`prose-scale-20260925T193853Z-39624f`: fresh 8.06M and 19.66M models, seeds 42/43,
4,096 updates / 33,554,432 tokens EACH on 200,000 TinyStories prose records.
Corpus 46,391,917 tokens; no code/math/tracking examples. BF16 embeddings,
context 512; equal tokens, not equal compute. No existing checkpoints overwritten.

Final story NLL: small 1.3828/1.3863 versus large 1.2797/1.2807. Small trains
39–46% faster, sampled driver 3.000 GB versus 4.019 GB, but fails the fixed
both-seed closeness gate. Neither size meets the absolute prose-quality gate:
each has just 1/32 fresh outputs with full coherence AND premise scores.
Grammar mostly works; role confusion, repetition and lost goals remain.
No useful-story-model claim, no default replacement, no automatic extension.

166 tests; data/tokens regenerated; 358 provenance hashes and 34 live Python
sources verified; all four full input streams reconstructed; eight checkpoints
replay 16 loss values and 96 stories. All 96 stories rated label-hidden before key.
Independent BOS-only decoding reproduces all strings: inherited stop ID 1 is a
control byte, not EOS, but never selected here. Correct that assumption before a
future generator run without modifying old snapshots. No whole-trajectory replay
claim. Single reviewer, small prompt set, reused development streams, greedy
short decoding and changed context vs history limit interpretation.

Next proposed task: compare a published TinyStories checkpoint on the same
prompts using its native tokenizer and verified total parameter count, before
choosing a training recipe to reproduce. No direct cross-tokenizer NLL comparison.
No reference weights downloaded or run queued. Precision and targeted v2 remain
deferred. No active jobs, commits or pushes; ignored data/weights local only.

## Current stopping point: checked short-continuation pilot complete

User deferred precision work and authorized targeted supervision with broader
retention checks. [Results](SHORT_CONTINUATIONS.md), [all144 samples](SHORT_CONTINUATIONS_SAMPLES.md),
[decision](records/short-continuations-decision.json). Run
`short-continuations-20260925T190214Z-9459f2`: both19.66M BF16 story parents ×
control/targeted,128 new updates /1,048,576 input tokens each. Fresh matched optimizer,
.1 base LR; targeted50% broad tokens and50% short records, prompt-masked loss.

3,072 checked targets;96 withheld character combinations and96 paired arrangements.
Both targeted models prefer checked endings over all corruptions on100% of new
combinations; arrangements75.0%/81.3% versus controls45.8%/28.1%. These are conditional
preference scores, NOT generated accuracy. Short generation exactly matches4/4
standard-order cases each, but0/4 and1/4 rearranged cases (parents/controls0/8).
Observed failures: self-giving, old holder keeping dropped object, skipped pickup.

Broader NLL rises~1.4–1.7% vs parent: passes2% tolerance. Overall adoption FAILS:
seed42 loses broad quality vs control and increases repetition vs parent; seed43
coherence below parent. Ratings from all144 label-hidden outputs, single reviewer,
reused broad prompts; subjective parent scores differ from earlier review passes.
No general replacement/default change. Narrow learned gain with real limitations.

163 tests;227 hashes; all data and4 input/mask streams regenerated; matched starts,
shared broad rows,128 optimizer counters verified. All6 checkpoint evaluations
reproduce144 strings,12 broad losses and5,376 continuation candidate scores.
No complete training-trajectory replay claim. No jobs remain; all local/uncommitted,
data/weights ignored and not Git-backed. Failed initial smoke preserved; fixed
smoke190105Z-b8099a passed after input/target-view aliasing fix and regression test.

## Current stopping point: embedding precision pilot complete

[Precision results](EMBEDDING_PRECISION.md): four branches from both 16.8M-token
parents, BF16 versus FP32 embeddings/moments, 128 updates / 1,048,576 new tokens each.
Run `embedding-precision-20260925T183552Z-89c863`; no jobs or defaults changed.
First-update BF16 left 88.38%/87.35% of FP32-shadow-changing coordinates unchanged;
FP32 left 0%. Numerical diagnosis supported, but final NLL gains only .021%/.015%.
Coherence seed42 .5→.5625, seed43 .625→.5; premise seed43 also falls. Both-seed
adoption and useful-story-improvement gates FAIL. All64 outputs rated with arm
labels hidden; prior prompts/single reviewer. No claim of reliable story reasoning.

158 tests passed;229 hashes checked; all4 aggregate embedding audits,16 losses,
64 final stories reproduce. Final checkpoint hashes/dtypes/counters and paired
streams verified. Full first-update model hashes match BF16 only; FP32 mismatch
also persists in isolated seed42 replay and remains unresolved. Do not call the
full training replay verified. [Decision](records/embedding-precision-decision.json).
No prediction received before launch. Data/weights remain ignored and local.

## Current stopping point: actual story training continuation complete

User authorized additional learning and predicted clear gains in consistent stories.
Completed `story-continuation-20260925T175635Z-8fc214`: both19.66M parents restored
exact model/optimizer/RNG state and resumed hashed data stream at batch1025.
Each received1,024 NEW updates/8,388,608 tokens;2,048 total steps/16,777,216 tokens.
All50,000 training stories encountered. Deliberate LR restart .05→.25→.05 original
base rates, restored moments, same architecture/corpus; not unchanged-schedule extension.

- New-story NLL42:1.500870→1.467398→1.414442;43:1.513487→1.478039→1.427143.
  Parent / +512 / +1024 updates; final gains5.76%/5.70%, both pass loss gate.
- Coherence out of2:42 .625→.250;43 .3125→.625. Grammar42 2→1.9375,43 unchanged1.875.
  Premise42 .4375→.375;43 .3125→.4375. Repeat4-grams42 7.061%→7.095%,43 9.994%→5.880%.
- Seed43 passes useful-improvement gate; seed42 fails coherence/grammar/premise.
  Overall BOTH-seed gate FAILS. Joint full stories42 1→0/16;43 0→1/16; neither reliable.
- User prediction not supported across seeds. Keep changed checkpoints as mixed
  evidence; no automatic parent replacement or best-seed selection. QA probes0, untrained.

[Protocol/results](STORY_CONTINUATION.md), [all samples](STORY_CONTINUATION_SAMPLES.md),
[verified record](records/story-continuation-result.json), [decision](records/story-continuation-decision.json).
155 tests;212 independent hash checks; complete2,048-step streams rebuilt and optimizer
counters/moment fingerprints checked. Four new checkpoints replay1,352 QA/64 stories/
16 losses. Parents separately reproduced676 QA/32 stories/8 losses before training.
All64 parent/final outputs rated before key reveal; prior development prompts and
single reviewer, not strong blindness. Smoke175552Z-e1fc16 passed actual state restore.
Training523.33/510.52s; sampled driver5.437GB, tensors.1795GB, released0 tensors.
No jobs remain. Original final test unopened; all local/uncommitted, data/weights ignored.

## Next task

Complete the authorized prose size comparison, verify artifacts/inference, and
report whether smaller approaches larger quality at equal token exposure and
whether either meets useful-story criteria. Do not extend budgets automatically.

## Prior stopping point: frozen decoding comparison complete

User authorized greedy vs nucleus top-p0.9 / temperature1.0; eight fresh prompts,
both large-corpus final models, sampling seeds101/202/303.64 outputs, no selection.
User predicted less repetition but remaining logic errors; supported, with worse
quality under sampling. Completed `story-decoding-20260925T174340Z-49e707`.

- Repeated4-gram mean42:8.576%→0.404%;43:4.244%→0.087% (greedy→sampled).
- Grammar out of2:42 2→1.292;43 2→1.042.
- Coherence:42 .625→.042;43 .250→.083. Premise:42 .625→.250;43 .250→.167.
- All64 reached96 tokens, none empty. No early-stop trick. Full joint scores
  0/16 greedy and0/48 sampled. Both fail acceptance; DO NOT adopt this sampler.
- Seed43 absolute5-point repetition gate has a floor problem (baseline<5%);
  independently fails all three subjective quality-retention gates. Gates unchanged.

[Protocol/results](STORY_DECODING.md), [all samples](STORY_DECODING_SAMPLES.md),
[verified metrics/gates](records/story-decoding-result.json).153 tests pass;
216 parent hashes plus64 replay input/source/output hashes verified. All64 token
sequences and outputs reproduce; weights unchanged before/after. Exact normalized
prompts absent from53,200 story records (not semantic novelty proof). Single-reviewer
ratings saved before key reveal. Initial MPS-float64 failure preserved at
`story-decoding-20260925T174232Z-92bd3b`; CPU-first conversion fixed and tested.
Generation41.39s/replay40.15s; sampled driver6.576GB/tensors.0776GB, released0 tensors.
No active jobs; no training, corpus changes or final-test access. All local/uncommitted.

## Previous next task (now completed)

Previously proposed: one additional8.4M-token training block for BOTH broader-data
parents with unchanged corpus/architecture. Define continuation schedule and fixed
quality/retention gates before launch; compare parents/intermediate/final checkpoints.
The larger-data held-out loss was still improving and prior training covered less
than one corpus pass. Hypothesis: undertraining contributes to errors; no guarantee
of coherent stories. This would update weights, unlike the completed decoding check.
No decoding sweep, extra corpus download or automatic run. Arithmetic audit deferred.

## Prior stopping point: broader story-data comparison complete

User authorized broader data with the19.66M architecture unchanged. Built
`data/story-scale-v1`:50,000 training stories/11,586,717 tokens and2,000 held-out
stories/462,341 tokens from64 verified1MiB windows spanning the pinned GPT4 source.
Original1,200 pilot stories protected from near overlap; all52,000 token records
and selection regenerated,136 dataset files verified.20-story editorial sample
retains noisy fiction consistently; not a fully polished corpus.147 tests pass.

Completed `story-scale-20260925T165227Z-84d6fa`: fresh small/large story-only models
× seeds42/43,1,024 updates/8,388,608 tokens each;256/1024 checkpoints. Same paired
initial weights, model, tokenizer, optimizer and compute. Corpus size, source
coverage and repetition filtering vary together, not record count alone.

- New-story loss small42:3.4363→4.5618; large42:1.9975→1.5009.
- Small43:3.4343→4.5832; large43:2.0296→1.5135.
- Broader data gives67.10%/66.98% lower final held-out loss. Both controls overfit.
- Grammar/coherence/nonrepetition means out of2: small42 .125/0/1.375,
  large42 2/.625/.875; small43 .5/0/1.25, large43 1.75/.375/.5.
- Full acceptance FAILS both seeds: repetition regresses both, seed43 coherence
  gain misses .5 threshold. Fully coherent stories1/8 and0/8; neither meets6/8.
- All arithmetic/tracking exact scores0, with no QA training in these fresh models.
  Not a retention comparison or a replacement for the tiny/3M specialist.

[Protocol/results](STORY_SCALE.md), [verified record](records/story-scale-result.json),
[story review](records/story-scale-story-review.json), [decision](records/story-scale-decision.json),
[loss plot](records/story-scale-loss.png).216 run/source/input/output hashes checked;
all8 checkpoints replay2,704 QA outputs,64 stories and32 losses. Full training
streams rebuilt; optimizer counters, budgets and paired initial weights verified.
All32 final stories reviewed before opening arm labels; single subjective reviewer.
New-story NLL measures65,536 targets, not all2,000 validation stories.

Training times494.99/511.46/531.60/496.82 seconds; sampled driver max5.432GB,
live tensors0.189GB. Released samples0 live tensors,0.625GB driver before exit;
not transient peaks. Smoke `story-scale-20260925T165155Z-078e7f` passed. No prediction
received before full launch. No active jobs or further training queued. Original
final test unopened; local/uncommitted, ignored data/weights need separate backup.

## Previous next task (now completed)

Proposed at that time: freeze these checkpoints and compare current greedy decoding
with one predeclared nucleus-sampling configuration on fresh prompts, both model
seeds and fixed sampling seeds; report all samples and score repetition/premise
consistency separately. Inference-only: no weight improvement claim. Determine
whether decoding contributes to loops before targeted training for persistent
story errors. No adaptive sweep or automatic longer run. Prior arithmetic audit
is deferred while this phase focuses on language generation.

## Prior stopping point: answer-focused fine-tuning comparison complete

User authorized the proposed full-text versus answer-focused comparison. Four
warm-start branches from curated20M parent seeds42/43;128 additional updates and
1,048,576 input tokens each, same input/order/parent weights, fresh identical
optimizers with base learning rates×0.1. Focus changes QA loss masking and domain
normalization, retaining full-story loss. Supervised training, no RL or tracker aid.

Run `answer-focus-20260925T163114Z-bc593a`:
- Seed42 parent/full/focus tracking163/204/222 of240; primary arithmetic5/4/3 of38.
- Seed43 parent/full/focus tracking221/221/223 of240; primary arithmetic10/5/3 of38.
- Both-correct pairs42:45/87/102 of120;43:101/102/103 of120.
- Focus story NLL7.57%/7.18% worse than parents, slightly better than full. Both
  continuation methods fail the5% parent story-retention threshold.
- Tracking gate passes; arithmetic, story and absolute reliability gates fail
  both seeds. REJECT as an overall upgrade; keep scoped tracking evidence and
  original curated baselines. No seed selection, longer run or model replacement.

[Protocol/results](ANSWER_FOCUS.md), [verified record](records/answer-focus-result.json),
[decision](records/answer-focus-decision.json).143 tests;96 hashes verified; all1,352
QA answers,16 stories and28 loss values reproduce from saved checkpoints. Full
128-step streams rebuilt to verify identical tokens, masks and supervision counts.
Focused supervised positions681,239/681,249 versus full1,048,576 by design.
Smoke `answer-focus-20260925T163037Z-6ec662` passed both objectives. No prediction
received before scoring. Original final test unopened; all jobs exited.

Sampled driver5.2875GB/live tensors0.189GB; explicit reference cleanup plus GC gives
0 live tensors before process exit, with~0.54GB driver allocation remaining. Not a
continuous peak measurement. Prior snapshots unchanged. Local/uncommitted; ignored
checkpoints/data need separate backup. Tiny/3M specialist weights unchanged.

## Deferred prior next task

Not queued: frozen training-set arithmetic answer audit for parent/full/focus models,
compared with the existing38 primary cases, split by operation and operand coverage.
Distinguish failure to fit training from failure to transfer before choosing another
training intervention. Do not automatically extend runs or optimize the same small
development set. No claim that more training or answer weighting alone solves math.

## Prior completed matched20M corpus pilot

User authorized the larger-model corpus comparison after four-object tracking.
Four fresh19,661,000-parameter GPTs, old/curated corpora × seeds42/43; exactly256
updates and2,097,152 tokens each. Same initialized weights per seed, architecture,
tokenizer and optimizer; token-progress cooldown common to both arms. No tracker aid.

Run `language-comparison-20260925T160315Z-103d8a`:
- Tracking old0/240 both seeds → curated163/240 (67.9%) and221/240 (92.1%).
- Both-correct pairs0/120 →45/120 and101/120.
- Primary arithmetic old0/38 →5/38 and10/38 (13.2%/26.3%).
- Candidate weighted NLL improves58.3%/58.7%; old-domain NLL worsens123.2%/126.1%.
- Story samples become more readable but remain incoherent; illustrative rubric
  0→2.5/6 and0.5→3.25/6. No completion scored2/2 on coherence.
Both promising-language/task-improvement gates pass; reliability and general-
replacement gates fail. Retain narrow candidate checkpoints; no broader replacement.
User predicted clear gains in stories and correct answers: gains observed, but
arithmetic remains weak and tracking seed sensitivity substantial. No generality claim.

[Protocol/results](LANGUAGE_COMPARISON.md), [replay verification](records/language-comparison-result.json),
[decision](records/language-comparison-decision.json).138 tests pass;92 hashes verified;
all1,352 task answers,16 story continuations and28 losses reproduce from checkpoints.
Original specialist final test unopened. All processes ended; no more runs queued.
Sampled driver5.287GB/tensors0.189GB; final cleanup sample retains references before
worker exit, not a zero-memory or peak-memory guarantee. Local/uncommitted; ignored
weights/data need separate backup. Existing3M/tiny specialist weights unchanged.

Initial adapter smoke `...160235Z-2db1a0` failed before training (optimizer required
train.device_type). Corrected smoke `...160256Z-0fe9f7` passed. Both retained.
Training-only12-story quality review retained immutable noisy pilot consistently;
no selective validation cleanup. Existing corpus pack manifest is historical and
still says candidate_not_trained; current model status is recorded here/in runs.

## Historical next task (now completed)

Proposed, not queued: bounded matched-token answer-focused fine-tuning versus full-
text continuation from each curated20M checkpoint, with training-only labels and
held-out arithmetic/tracking checks plus story-loss retention. Predeclare budget
and gates before running. This tests answer accuracy directly. Do not automatically
extend training, merge corpora, or resume hyperparameter search.

## Prior completed capability: two, three and four objects verified

User explicitly requested a third/fourth object and tests. Implemented1–4 objects
with independent predicted memories, sharing the SAME frozen626-parameter drop
tracker. Deterministic router broadcasts moves and sends place/pickup/drop to the
named object. Neural local transitions/readouts remain learned; routing and memory
isolation are engineered, not newly learned joint attention. Zero training updates.
Contract remains two people, three rooms, legal canonical-format stories.

Run `multi-objects-20260925T155024Z-c4278e`; both frozen seeds pass every gate:
- 192/192 stories EACH for2/3/4 objects;576 total,36,000 events per seed.
- Every object state and room answer correct at every step, lengths25/100.
- 288/288 complete counterfactual pairs; shared/split carriers and handoffs.
- All864 old one-object stories reproduce saved outputs exactly per seed.
- 28,216 untouched-object checks;1,152 projected stories /57,892 retained-event
  comparisons;288 renamed trajectory pairs /18,000 event comparisons all pass.
These related checks are not independent statistical samples or a general guarantee.

[Protocol/results](MULTI_OBJECT_TRACKING.md), [verified record](records/multi-object-result.json),
[actual four-object demo](records/four-object-demo.json).134 tests pass; full frozen
inference/simulator replay, dataset regeneration, source/parent/output hashes and
transformations verified. No weight changes, final-test/GPT/20M work or active jobs.
Local/uncommitted; original checkpoints/data remain ignored and not Git-backed.

Try `scripts/track_objects.py` with `--checkpoint` pointing to either verified drop
checkpoint, `--objects key book coin cup --story examples/four-objects.txt`, via
`uv run --frozen python`. Exact command in guide. The old one-object CLI is intact.
Names/shape/syntax validated; semantic legality remains a caller precondition.

## Historical tracking follow-up (not queued)

The requested four-object support is complete. A separately scoped useful next
change would be a semantic illegal-event validation contract (non-holder drop,
remote pickup, repeated placement) before expanding accepted input. Not implemented
or queued. Do not automatically train more models or expand object/person limits.

## Prior defined-format drop capability

User chose reliable tracking with a defined input format, followed by one useful
capability at a time, and authorized this implementation. This supersedes the
prior unfamiliar-language objective/pause for the completed bounded drop batch.
Broader wording and20M training remain separate. See [drop protocol/results](DROP_TRACKING.md).

Extended the small entity tracker, NOT the GPT extractor: deterministic four-form
canonical parser plus learned state transitions/readout. Added drop action bit and
a generic candidate-equals-subject-previous-value feature; input13→15, parameters
562→626. Copied old learned weights, new feature columns zero; fresh AdamW state.
Simulator already supported drop; baseline simulator/tracker sources unchanged.

Both seeds warm-started from earlier entity trackers,5,000 CPU updates each (~2.10s).
All624 enumerated legal local transitions correct, including24/24 drops (0/24 before).
Both preserve432/432 old stress stories and solve432/432 new drop stories with
EVERY intermediate state/answer correct;216/216 pairs each. Lengths10/25/100,
release-stays, other-person repickup, repeated cycles, renamed entities/rooms.
Each suite contains216 underlying trajectories before renaming. Local rules are
all training-covered: tested composition/renaming, not novel-rule discovery.

- Seed42 `drop-tracker-20260925T152234Z-960fa3`.
- Seed43 `drop-tracker-20260925T152306Z-abb074`.
- Pipeline smoke `drop-tracker-20260925T152207Z-03554f`.
- Earlier packaging smoke `...152128Z-ec8333` failed before training because the
  snapshot lacked experiment.json; packaging fixed, failed snapshot retained.
- [Verified result](records/drop-tracker-result.json), [actual demo output](records/drop-demo.json).

130 tests pass. Original frozen parents reproduce prior stress predictions exactly;
expanded initialization preserves old outputs. Full old/new checkpoint inference
replayed in verification, dataset/simulator/source hashes and Adam/batch counts
checked.156,000 training transitions/624,000 labels each. CPU only. No active jobs,
final-test access, GPT/20M updates, commits or publication. Weights/data Git-ignored.

Runnable tool: `scripts/track_canonical.py --checkpoint RUN/training_checkpoint.pt
--story examples/drop-story.txt` via `uv run --frozen python` (see guide).
Contract: two people, one object, three rooms; legal move/place/pickup/drop events
in exact canonical wording. Syntax/types validated; semantic legality is a caller
precondition, not implemented as a safety layer. No gold state or simulator inference.

## Historical evidence consolidation (objective superseded)

User accepted pausing new training and selected **generalization to unfamiliar
natural-language wording** as the next-phase objective. Authoritative decision:
[RESEARCH_DECISION.md](RESEARCH_DECISION.md), [baseline/verification record](records/research-decision.json).
This supersedes the previous suggestion to immediately design/run another syntax
curriculum. No new training or inference was performed in this consolidation.

Retain both earlier structured checkpoints as comparison baselines, NOT validated
reliable models: `structured-extraction-20260925T144330Z-9c663d` (42) and
`structured-extraction-20260925T144513Z-824b5b` (43). Balanced replacements rejected;
all snapshots remain intact. Structured unfamiliar scores81.3%/88.9%, but later
syntax confirmation72.5%/0.8% shows serious limitations. Balanced data worsened
primary transfer while fixing older diagnostics. Combining those gains is unproven.

Verified393 recorded file hashes across five completed snapshots. Prior125 tests
remain the latest implementation test result; no code change or rerun today for
this consolidation. Final test unopened;20M track unchanged; local/uncommitted.

## Prior balanced data training — rejected

User authorized actual training with balanced entity/context substitutions.
Two fresh 2,523,591-parameter structured models, 2,000 updates each. Same5,712
occurrence IDs, action/template assignments and exact batch schedule as earlier
structured baselines; fixed shuffled coverage of all1,584 training-template prompts.
Architecture/loss/optimizer unchanged. No held-out wording enters training.
No user prediction received before scoring.

Both fit all5,712 balanced training events and original672 stories perfectly.
But unfamiliar-group story accuracy REGRESSES81.3%→33.3% (seed42),88.9%→51.4% (seed43).
Syntax68.8%→0% /83.3%→25%; both_new75%→0% /83.3%→29.2%. Familiar/lexical/long stay100%.
Fresh predeclared syntax confirmation240 stories:72.5%→68.3% /0.8%→0% (baseline
seed43 was already weak here). Improvement/reliability/confirmation gates FAIL.
All240 older diagnostic stories now correct both seeds, a real but scoped gain.

Swap flips fall for names/rooms but not universally: actor80→14 /36→31; object
12→18 /0→3; room54→0 /24→0; schema order0→0 /0→3. Fewer flips can mean consistently
wrong: seed42 relative movement forms0/144; seed43 relative pickup forms0/48.
Entity balancing alone was insufficient. Retain previous structured baselines;
new candidate snapshots preserved, no deployment/replacement or deletion.

- Smoke `balanced-extraction-20260925T150013Z-97265f`.
- Seed42 `balanced-extraction-20260925T150127Z-cf052e`.
- Seed43 `balanced-extraction-20260925T150327Z-c56b12`.
- [Protocol/results](BALANCED_EXTRACTION.md), [verified record](records/balanced-extraction-result.json).

125 tests pass. Hashes, data regeneration, exact batch/action/template exposure,
Adam counters, grid scores and full old/fresh tracker replay verified. Initial
controls match parents; all720 development outputs/histories reproduce on reload.
32,000 events/96,000 categorical labels each,71.88/73.39sec training. Maximum sampled
MPS driver0.260GB, final tensors0 (not continuous peaks). No active jobs, original
final test unopened,20M unchanged. Everything local/uncommitted; weights ignored.

## Prior frozen entity-swap diagnostic

User authorized diagnostic only. Zero training updates. Run
`entity-swaps-20260925T145350Z-be4126` evaluated 5,280 local-event prompts per frozen
structured extractor (seeds42/43): all60 action-specific wording templates across
familiar people/objects/rooms, both schema-person orders. Full grid declared before
scoring. No prediction received before scoring. No whole-story accuracy claim.

Both models100% trained forms and lexical forms. New syntax92.4%/97.7%, both_new
94.3%/95.5%, old wording88.3%/95.5% exact EVENT triples. Of60 templates,55/56 entirely
correct and5/4 mixed; none entirely wrong. Errors depend on entity/context choices
WITHIN particular structures. Structure-only explanation is insufficient.

Concrete seed43: "The person taking the key is Leo." correct, but changing Leo to
Maya (same schema) gives `place key Maya`. Seed42: same movement sentence about
Sam/kitchen, changing only unrelated schema object book→key changes correct
`move Sam kitchen` to wrong `place Sam kitchen`. Schema-order reversal produces
zero correctness flips in either seed; not a guarantee of identical logits.
Active-person flips80/1920 and36/1920 blocks; object12/2640 and0; room54/1440 and24/1440.
Blocks overlap; no independence/CI claims. All entities familiar. 1,235 trained-form
prompts overlap training; other families zero exact overlap. No unseen-language
or general verb-meaning breakthrough implied by this diagnostic.

[Protocol/results](ENTITY_SWAP_DIAGNOSTIC.md), [verified record](records/entity-swaps-result.json).
122 tests pass. Both parents reproduce every saved development event output.
Parameters unchanged; all snapshot hashes, grid regeneration and scores verified.
Max phase-sampled driver0.198GB;65,536 tensor bytes referenced by final loop variable
until process exit. Not continuous peaks. No active jobs. No final-test access,
20M changes, commits or publication. Weights/data remain local and Git-ignored.

## Prior structured extractor comparison

User approved learned action classification and pointers to visible entity mentions;
predicted "Both action recognition and argument selection become reliable."
Two fresh 2,523,591-parameter extractors (same GPT backbone, replaced output heads),
2,000 updates each, same 672 stories/5,712 event occurrences and exact batch exposure
as broader generative baselines. Frozen 562-parameter tracker unchanged. No type /
action masks or gold inference input; hand-written schema mention finder only.

| Newer development group | Seed 42 baseline → structured | Seed 43 baseline → structured |
|---|---:|---:|
| Familiar forms | 100% → 100% | 100% → 100% |
| New syntax | 52.1% → 68.8% | 89.6% → 83.3% |
| New verbs/location words | 20.8% → 100% | 27.1% → 100% |
| Both new | 31.3% → 75.0% | 29.2% → 83.3% |
| Longer familiar forms | 100% → 100% | 100% → 100% |
| Unfamiliar groups pooled | 34.7% → 81.3% | 48.6% → 88.9% |

Both train stories/pairs/event triples 100%. Large gains, but reliability FAILS.
Strict improvement gate also FAILS: seed 43 new-syntax answers regress by 3/48.
Old diagnostics: seed 42 wording 23→11/48, both 23→9/48 regress; seed 43 improves
27→36/48 and 29→34/48. Do not call this universally better or solved generalization.
User prediction only partly supported. New-verb success may exploit unique action
argument-type signatures; no evidence of broad verb understanding.

New syntax/both event action accuracies 96.25%/98.33%, argument accuracies 98.33%
both seeds, yet many whole stories fail. Actual seed 43 error: "The person taking
the book is Maya." → `place book Maya`. Every failed newer group story has invalid
extraction; successful ones have complete correct state histories. No repair.

- Smoke `structured-extraction-20260925T144216Z-cf0f15`.
- Seed 42 `structured-extraction-20260925T144330Z-9c663d`.
- Seed 43 `structured-extraction-20260925T144513Z-824b5b`.
- [Protocol/results](STRUCTURED_EXTRACTION.md), [verified record](records/structured-extraction-result.json).

119 tests pass. All 480 development triples/answers/histories reproduced after
checkpoint reload in each worker. Parent/source/data/output hashes, dataset
regeneration, exact training event exposure, Adam counters, scores and full own-state
tracker replay checked. 32,000 events/96,000 categorical labels each; not a matched
output-token/FLOPs/parameter comparison. 72.62/73.56 seconds training. Max sampled
MPS driver 0.227 GB; end live tensors 0, not continuous peaks. No active jobs.
Everything local/uncommitted. Original final test, old weights and 20M data unchanged.

## Prior broader extraction-language comparison

Same trajectories, expanded training from 3 to 12 forms/action. Two fresh 3,539,012
parameter generative extractors,2,000 updates. New-suite overall 60.8%/69.2%, but
unfamiliar-only 34.7%/48.6% and new verbs 20.8%/27.1%; perfect training. These are the
structured comparison baselines. Previously observed development sets remain
diagnostics, not fresh blind tests. [Protocol](EXTRACTION_LANGUAGE.md).
Baselines: `extraction-language-20260925T142131Z-df5292` and
`extraction-language-20260925T142345Z-dc9570`.

## Prior longer curated-direct training

Both direct-answer GPTs faithfully continued from 2,000 to 5,000 total updates.
Both fit training perfectly, but dev accuracy only 91.7%/76.3%, pairs 84.2%/59.2%.
Seed 42 gained one answer; seed 43 improved from 55%, resolving underfitting without
meeting reliability. User prediction of perfect fit with difficult transfer held.

- Seed 42: `curated-continuation-20260925T140541Z-8338e8`.
- Seed 43: `curated-continuation-20260925T140825Z-c1c923`.
- [Continuation protocol](CURATED_CONTINUATION.md),
  [verified record](records/curated-continuation-result.json).

Continuation adapter preserves Adam/batch/RNG and exact parent predictions.
Diagnostic implementation fixes: clone optimizer checkpoint trees; post-GPU-update
comparison uses numerical tolerances (1e-6 model, 1e-7 Adam), not bitwise equality.
Nine disposable checks retained, five failed. Full runs used original runtime
mode and parents, not diagnostic branches. [Diagnostics](records/curated-continuation-diagnostics.json).

## Prior curated-data comparison

672 curated training stories, 240 development stories, five separate groups:
familiar, unfamiliar wording, unfamiliar order, both, length 15. Fixed two people,
one object, three rooms; move/place/pickup only. No full trajectory overlap.
Unseen wording prompts all training-unseen, but familiar local events mostly seen.

At 2,000 updates, original-data direct answers 45.0%/39.6%, curated direct 91.3%/55.0%,
hybrid 60.0%/79.6% for seeds 42/43. Curation improved BOTH seeds; hybrid advantage was
seed-dependent. Both hybrids 100% on familiar/order/long, but wording fails. Oracle
events give tracker 240/240; do not report that as end-to-end hybrid performance.
[Prior protocol](CURATED_TRACKING.md), [record](records/curated-tracking-result.json).

## Separate 20M candidate corpus: prepared, not trained

`data/small-language-curriculum-v1`: 2,845 train / 467 validation records, 322,497
stored training tokens. Downloaded bounded 4 MiB TinyStories GPT-4 source-train
prefix at revision `f54c09fd23315a6f9c86f9dc80f725de7d8f9c64`; preserved card,
CDLA-Sharing-1.0 provenance, raw bytes and hashes. 1,200 stories selected plus
1,200 checked arithmetic examples and 912 simulator-checked tracking questions.
Proposed sampling by tokens: 60/20/20 stories/arithmetic/tracking. Record/token
reproduction, existing loader and packing verified. Normal downloader exit.

Candidate is NOT a fully polished general corpus. A six-story editorial spot
check found defects in one; establish a quality policy on a separate training
sample before 20M training. Ordered arithmetic split also exposes reversed
operand pairs: primary future math task evaluation is fixed to 38 unexposed
exercises, with 60 exposed validation exercises reported separately. Common
language validation stream stays unchanged. No 20M runs or architecture changes.
[Corpus/evaluation design](SMALL_LANGUAGE_CURRICULUM.md),
[manifest](records/small-language-curriculum-manifest.json),
[verification](records/small-language-curriculum-verification.json).

Keep existing mixed-v2, KJV sources and weights intact. The 19,661,000-parameter
mixed code/math/Bible/conversation model is not a demonstrated useful assistant.
Keep MATRIX_LR .025 baseline; compare loss only on common evaluation streams.
Earlier SmolTalk pilot (512 conversations, 456/56) stays separate; no pretrained
assistant selected or downloaded. Its older streaming downloader needed exit143
termination; new TinyStories bounded downloader is a separate path.

## Prior frozen entity tracker evidence retained

562 parameters: shared entity/value update scorer plus learned relational room
readout. Explicit types/role/equality features and fixed canonical parser are
hand-designed structure, not general language understanding. Original same-data
training: 672 stories/3,360 transitions, seeds 42/43, 5,000 CPU updates (~1.96sec).
Both 100% original development state/answer checks; initial/zero controls 0/672.
Frozen stress suite: 432 stories, 19,440 events, lengths10/25/100, repeated moves,
late pickup/placement, renamed vocabulary. Both seeds all correct without updates.
216 underlying trajectories before renaming; not 432 independent trials.

- Parent42: `entity-tracker-20260925T125828Z-7c657a` (used frozen by new hybrids).
- Parent43: `entity-tracker-20260925T125903Z-85331d`.
- Stress: `entity-stress-20260925T131134Z-d53b82`.
- [Architecture](ENTITY_TRACKER.md), [stress](ENTITY_STRESS.md).
- [Prior one-event GPT](TRACKING_TRANSITIONS.md), [full traces](TRACKING_EVENT_TRACES.md),
  [state targets](TRACKING_STATE_TRAINING.md): richer target experiments failed
  reliability and did not establish that written reasoning fixes tracking.

Prior proposed drop extension is superseded by current user-approved data focus;
it was not implemented. No RL, hidden-thinking-token training, or automatic
learning from evaluation answers has been added.
