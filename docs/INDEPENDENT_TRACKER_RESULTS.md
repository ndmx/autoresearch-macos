# Three independent tracker additions

September29,2026. All three requested additions were built and evaluated separately.
[Protocol](INDEPENDENT_TRACKER_PROTOCOL.md),[usage](INDEPENDENT_TRACKER_USAGE.md),
[verified metrics](records/independent-tracker-results.json).

## Paired model comparison

| Check | Original adapter | Same weights, constrained final JSON | Copy-trained adapter, ordinary decoding |
| --- | ---: | ---: | ---: |
| Fresh semantic event accuracy | 95/96 | 95/96 | 96/96 |
| Fresh schema/declared-role validity | 95/96 | 96/96 | 96/96 |
| Retained event accuracy | 64/64 | 64/64 | 64/64 |
| Entire correct20-event stories | 4/4 | 4/4 | 4/4 |
| Objective preservation | 6/6 | 6/6 | 4/6 |
| Two prose samples | Baseline | Identical to baseline | One clear agency contradiction |

The baseline's single fresh failure swapped a person and object in a drop event.
Constraints forced a role-valid event but chose the wrong person,Neri Stone,where
the correct subject was Kian West. The copying adapter fixed that case without
constraints. This is one observed training gain,not broad reasoning evidence.

The copying adapter also answered9×8as9 and failed to sort8,2,5. In its glove story,
the child first returned a glove,then thanked the owner for returning it,reversing
who performed the action. It therefore fails objective and prose preservation and
is rejected as a replacement. The frozen original adapter remains the default.

The frozen gain gate required two net fresh fixes. Baseline made onlyonefresh error,
so neither challenger could meet that gate on this suite. We did not replace tests
post-hoc to manufacture a passing result. Constrained decoding demonstrated format
validity,not improved semantic accuracy;it remains an explicit experimental option.
No combined constraint+copy arm was run. Do not infer that combining them fixes
regressions or improves accuracy.

## What was implemented

`entity_constraints.py` builds a token trie of ALL role-valid canonical events
using only declared entity lists. It does not receive the sentence,gold answer,
world state or validation feedback. It activates after native `</think>` and forces
a complete event then EOS. The model can still choose a wrong declared entity.
All248matched baseline/constrained reasoning prefixes were identical;240extraction
calls activated the mask. Non-extraction preservation prompts used ordinary decoding.

`train_copying.py` trained a separate copy of the previously accepted adapter on
384new compound-name extraction targets,128old training extraction rows and32old
training-origin prose rows. One pass544examples/136updates,296.70seconds,1,605,632
trainable LoRA parameters. Native synthetic rationales restate checked fields;
they are not teacher reasoning traces. Base fingerprints stayed unchanged;adapter
fingerprints changed; saved tensors reloaded exactly. No old evaluation failures
or heldout outputs entered training. New extraction train/eval name pools differ.

`tracker_history.py` and `query_history.py` answer location/holder at a step,before
an event,and previous distinct known holder before a person's latest observed
pickup. Event0is unknown. They validate and replay only committed events,refuse
future queries,return supporting event references and load no model. A bound
`HistoryTool` interface accepts query arguments without model-controlled file paths.
This is a new deterministic tool capability,not learned historical reasoning or
proof that the model can autonomously select the tool.

`track_variant.py` exposes independent explicit arms. The original `track_story.py`,
its default adapter and existing journals were not modified. Copy arm is retained
only as a rejected experimental artifact. Both variant CLIs completed a six-event
integration example;history queries against those journals were correct and
read-only. These functional smoke examples do not replace the frozen evaluation.

## Verification and limitations

101software tests pass. The real MLX mask and full constrained generation were
smoke-tested. Initial integration defects were corrected: this MLX version has no
`full_like`,and its generation loop makes a look-ahead request after EOS. The first
constrained evaluation failed before recording any scored cases;its run was
preserved. The compatibility run used the same frozen data and settings. A separate
test-harness tokenizer-length assumption was corrected before successful smoke.
No resource-failure retry,training sweep or second training candidate occurred.

744recorded comparison generations,data hashes and source snapshots were audited.
History was also demonstrated on an earlier successful model-run journal without
modification. [History demo](records/tracker-history-demo.json),
[variant CLI demo](records/independent-tools-cli-demo.json),
[prose review](records/independent-tracker-prose-review.json).
Training peak1.467GiB;comparison peak1.195GiB;max comparisonRSS1.322GiB;no new swap.
Original11GiBMLX/8GiBRSS/128MiBswap caps respected. No pending jobs,weight merge,
reserved-final/confirmation access,commits or pushes. All artifacts remain local.

Small controlled grammar,one sampling seed,96fresh events,four short stories and
eight preservation prompts limit the conclusions. The two prose samples were
reviewed unblinded. These tests do not establish arbitrary wording/name reliability.
Keep the old narrow adapter;use history tooling as documented;keep constraints
optional;do not promote the copying checkpoint. Future training work,if authorized,
should address capability retention under a newly frozen protocol before scaling
another copying run. Do not train on these evaluated failures automatically.
