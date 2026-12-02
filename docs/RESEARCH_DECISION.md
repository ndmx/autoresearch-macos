# Research decision: unfamiliar-language generalization

Historical decision, superseded by the user’s later choice of defined-format
tracking and the bounded [drop extension](DROP_TRACKING.md). Evidence and stopping
discipline below remain relevant; its objective/pause are not the current task.

Decision recorded September 25, 2026 after the user questioned whether successive
experiments were making convincing progress. The user selected **generalization
to unfamiliar natural-language wording**, rather than reliability limited to a
fixed language format. New training is paused. This document supersedes the
previous automatic-next-step suggestion of another syntax curriculum.

## What the evidence establishes

These are story-answer accuracies, with both seeds shown separately. Scores are
from saved verified records, not new inference in this consolidation.

| Comparison | Seed42 | Seed43 | Decision |
|---|---:|---:|---|
| Generative → structured outputs, unfamiliar groups (144 stories) | 34.7% → 81.3% | 48.6% → 88.9% | Useful scoped gain; retain structured checkpoints as comparison baselines |
| Structured → balanced entities, same unfamiliar groups | 81.3% → 33.3% | 88.9% → 51.4% | Reject balanced replacement |
| Structured → balanced, additional syntax confirmation (240 stories) | 72.5% → 68.3% | 0.8% → 0% | Neither reliable; no confirmation gain |

The structured-output experiment itself failed its full no-regression and
reliability gates. Retaining its models as a baseline is not promotion to a
reliable product or a claim that the experiment fully succeeded. The very low
seed43 confirmation score also limits confidence in its earlier high aggregate.

Balanced training fixed all 240 older diagnostic stories in both seeds, while
causing larger regressions elsewhere. This is evidence of a tradeoff, not evidence
that combining checkpoints, continuing training, or adding another loss will
preserve both sets of strengths. The two alternatives were trained from scratch;
this did not demonstrate catastrophic forgetting during continuation.

The frozen swap diagnostic establishes entity/context sensitivity within certain
constructions. It does not establish the model's internal mechanism. Fewer swap
flips can reflect uniformly wrong answers, as the balanced experiment showed.
Perfect training accuracy and finite-template success do not establish language
generalization. The 562-parameter tracker is reliable on the tested canonical-rule
stress suite; that does not make the language front end reliable.

Sources: [structured results](STRUCTURED_EXTRACTION.md),
[swap diagnostic](ENTITY_SWAP_DIAGNOSTIC.md), [balanced results](BALANCED_EXTRACTION.md).
Machine-readable selection and source hashes: [decision record](records/research-decision.json).

## Retained checkpoints

Keep BOTH seeds; do not select a winner after inspecting one diagnostic.

- Seed42: `runs/structured-extraction-20260925T144330Z-9c663d/training_checkpoint.pt`.
- Seed43: `runs/structured-extraction-20260925T144513Z-824b5b/training_checkpoint.pt`.

Balanced candidates remain preserved as rejected comparison evidence. No weights
are merged, moved, deleted or designated for deployment. The 20M corpus/model
track stays separate. There is no newly authorized ensemble, routing, distillation,
continuation or training run.

## Scope and success criteria for the next phase

The first milestone concerns unfamiliar wording of the EXISTING miniature-world
rules: two people, one object, three rooms, move/place/pickup. It is not yet a
claim about unrestricted English, pronouns, ambiguity, extra actions or general
assistant behavior. Any scope expansion needs its own labels and evaluation.
These three actions have unique argument-type signatures, so even high accuracy
cannot by itself prove understanding of verb meaning.

Before training, fix a new evaluation design that separates unseen syntactic
families, unseen vocabulary and their combination. Group splits by construction
and vocabulary families, not just story IDs. Preserve paired counterfactual
stories and measure complete state trajectories. Audit template/prompt overlap,
semantic trajectories and label correctness. Include a simple explicitly labeled
rule/type-based reference to expose how much the restricted task permits shortcuts;
do not silently use it to repair neural answers.

Previously inspected sets, including the recent six-template confirmation, are
now development diagnostics. They must never be relabeled as fresh blind tests.
Adding them to training would measure coverage of taught material, not transfer.
The original reserved final test remains unopened; do not assume its old design
is sufficient for this language-generalization objective.

Proposed phase milestone, to be locked in a concrete protocol before execution:
>=95% final answers, >=90% both-correct pairs and >=95% complete correct state
trajectories in EACH unseen-language stratum, BOTH seeds. Require no regression
on the fixed critical development groups relative to the retained same-seed
baseline. Report numerators/denominators and all regressions, not just a pooled
score. Training fit, event accuracy and swap consistency are supporting diagnostics.
Thresholds are engineering targets, not statistical guarantees; sample sizes and
construction-level uncertainty must be specified before scoring. Gains below this
milestone may be research evidence, but cannot be called reliable generalization.

## What must justify another run

A concrete proposal must supply all of the following, before authorization to train:

1. One falsifiable hypothesis tied to a measured failure, with a competing
   explanation and a diagnostic that can distinguish them.
2. One primary intervention, an unchanged comparator, and the precise claim a
   positive result would support. More familiar examples alone are not evidence
   for a new generalization mechanism.
3. Fixed train/development/held-out definitions, overlap audits, per-group metrics,
   an acceptance gate, and a disconfirming outcome. Specify what remains unknown.
4. A bounded budget and stop rule. For this small specialist, the default ceiling
   is one disposable smoke and one two-seed batch, at most 2,000 updates or 180
   training seconds per full run. A proposal needing more must explain why first.

A syntax-focused curriculum remains an untested candidate, not the chosen next
solution. The current evidence locates a weakness; it does not yet show that the
curriculum would overcome it. No ensemble-complementarity study is needed to
complete this consolidation, and none was run.

## Stopping and decision rules

Do not launch training until the proposal and evaluation design meet the above
requirements and the user authorizes that concrete experiment. This records the
user-approved pause; it is not a new permission requirement for routine checks.

No adaptive seed additions, epoch extensions, wording patches or threshold changes
after scoring. A failed smoke permits implementation repair, with the failed
snapshot preserved; it is not an opportunity to tune predictive performance.

If either seed fails a required acceptance gate, reject the candidate as a
replacement and stop that experiment line. Preserve the result. Do not immediately
queue a slightly renamed variant. Revisit the assumptions and the evidence before
proposing a distinct mechanism. If training improves but unseen-language behavior
does not, conclude that training fit was insufficient, not that more epochs must
be the answer. If results only improve inspected material, record a coverage gain.

The next task is a written experiment case and evaluation specification, with no
training. If no compelling falsifiable case can be made, retain the baseline and
stop this line rather than consume another run. There is no guarantee that the
current small model and synthetic curriculum can reach the selected objective.

## Verification of this consolidation

Rechecked 393 recorded input/output file hashes across the two structured runs,
two balanced runs and frozen diagnostic; all match their completed snapshots.
This was document/record work only: no inference, optimization, final-test access
or full test rerun. The prior implementation suite passed 125 tests. Documentation
links and whitespace are checked separately. Changes remain local/uncommitted;
ignored datasets/checkpoints are still not backed up by Git.
