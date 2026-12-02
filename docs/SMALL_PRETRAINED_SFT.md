# Small pretrained model: bounded supervised training loop

September26,2026. User explicitly authorizes choosing and running a practical small
pretrained-model fine-tuning path. This supersedes the proposed from-scratch20M
architecture comparison. No RL in this run; no automatic hyperparameter sweep.

Choose HuggingFaceTB/SmolLM2-360M-Instruct, pinned revision recorded by downloader.
Native chat format; local artifact SHA256 and upstream LFS hashes verified. It has
an existing language foundation, unlike the random20M smoke model. Original1.7B
tracking adapters and all previous artifacts remain intact. Model source/license:
https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct (Apache-2.0).

Data:1,024 filtered short TinyStories continuations from the existing checked prose
pack,256 simulator-checked two-object state summaries,1,024 balanced object tracking
QAs from256 fresh story variants,512 deterministic formatting/list instruction tasks.
Natural prose receives automated length/dedup filters and a12-example editorial
spot check, not a claim of verified logic in every story. Simulator labels and state
summaries are exact. TinyStories source provenance/license retained from existing
prose pack; pretraining overlap with the downloaded parent is unknown.

Sample40% story (including checked summaries),40% tracking,20% instruction;
deterministic shuffled pools,10-example blocks,seed42. No data from final evaluation
enters training. Separate development set32 prose targets+128 tracking QAs+32
instructions selects among checkpoint600/1200 by .4*storyNLL+.4*trackingNLL+.2*instructionNLL.
Final frozen set128 tracking QAs+32 composition QAs+32 instructions+16 story outputs
(8 new prompts,8 earlier retention prompts), evaluated only after selection. Same
final prompts evaluated on unchanged parent. Scenarios share familiar templates;
this is not unseen-template or general intelligence proof. Final task score rules
are existing semantic scoring for tracking, exact normalized answer for formatting,
JSON parsed equality for JSON tasks, and unblinded0–2 grammar/coherence/premise story
review. All variants of a scenario remain in their assigned split. Original
specialist final test remains unopened.

Training: fresh r16 alpha32 LoRA on q/v projections of all layers,dropout.05;
frozen FP16 parent,FP32 adapters,MPS.1,200 optimizer updates,2 microexamples/update,
AdamW2e-4,weight decay0,gradient clip1,60-update warmup then cosine decay to10%.
Assistant-answer-only loss; EOS supervised; maximum512 tokens,no silent truncation.
4-update longest-example smoke first,discarded. Full run starts from untouched
parent. Save adapter at600 and1200,optimizer/RNG checkpoint at end,training metrics,
exposure per group,source/config/data snapshots and hashes. Select checkpoint by
frozen development objective only; this is one seed,exploratory,not confirmation.

Caps:8GiB driver,10GiB RSS,512MiB swap growth,5min smoke and45min full train/eval.
One model in memory. Stop on numerical/resource failure; do not silently change
budget. Verify base weights unchanged,adapter weights changed,serialized tensors,
fresh-process selected-adapter loading and evaluation fingerprints.

Success gate versus same360M parent: >=16/128 tracking-answer improvement;
instruction accuracy loses<=2/32; story full coherence+premise loses<=2/16 and each
mean loses<=.25. Report composition separately without claiming success from it.
Also report absolute story reliability threshold12/16 full coherence+premise;
relative improvement does not automatically yield a useful general model. No RL
promotion or extension based on this single run. If gates fail,preserve checkpoint
as experiment rather than replace parent. User does not need to choose routine
implementation details; report actual outcome and one next decision.

## Launch status

Downloaded361,821,120-parameter model artifact pinned to
`a10cc1512eabd3dde888204e902eca88bddb4951`; upstream weight hash and all local files
verified. Final counts/sizes in [data](records/small-sft-data.json); preflight pack
preserved separately. Opening-prompt dedup applied before training,one editorial
contradiction excluded; [review](records/small-sft-editorial-review.json).
The4-update [smoke](records/small-sft-smoke.json) passed with1,638,400 trainables,
finite gradients,changed adapter and unchanged parent.1,200-update pilot launched
as `small-sft-pilot-20260926T093004Z`,step200 verified at closeout. This
is a status snapshot,not a completion/result claim. A bounded completion monitor
will run final evaluation and automatic scoring once training succeeds. Human-style
story review must still be completed before the quality decision is final.

[Launch/status pointers](records/small-sft-launch.json),
[helper-source snapshot](records/small-sft-source-support.json),
[fixed prose samples](SMALL_SFT_DATA_SAMPLES.md). Main process logs in
`/tmp/small-sft-pilot.log`; checkpoint/loss artifacts persist under `runs/`.

## Documented fixed-shape retry

First pilot stopped before checkpoint600 when system-wide swap growth exceeded
512MiB (~548MiB); sampled driver5.606GiB,RSS2.35GiB. This is a resource-cap failure,
not evidence of numerical failure; system-wide swap does not isolate this process's
contribution. Its failed run and logs are preserved. No partial model checkpoint
was saved before600; retry starts from untouched parent,not an optimizer resume.

One bounded retry uses fixed256-token padded inputs for every training/development
example (all real lengths<=222),attention masks and -100 padding labels. No truncation,
no data/learning-rate/update-limit/resource-cap changes. This targets variable-shape
Metal cache/graph allocation growth; throughput may change. Padding changes kernel
execution and dropout RNG consumption,so no bitwise equivalence claim. Record actual
and padded token exposure separately. New `*_small_sft_fixed.py` scripts and
`small-sft-fixed-*` records isolate this retry. Repeat4-update smoke before full1200
updates. All final scoring gates unchanged. Stop again if the same cap recurs; no
further automatic retries or raised limits. Selected fixed-run adapter is used by
the local inference command only after successful completion.

### Padding implementation correction before training

The first fixed-shape pilot failed its finite-validation assertion before any
optimizer update. The masked FP16 MPS path produced a non-finite loss; its failed
record/source snapshot are preserved under `small-sft-fixed-*`. Corrected runner
uses causal right-padding with ignored (-100) padding loss and no explicit attention
mask. Future padded tokens cannot affect earlier real tokens in causal attention.
This is not suppression of a non-finite loss; finite checks stay enabled.

A dedicated three-task padding diagnostic records unpadded versus padded valid
logits/losses. FP16 changes in sequence shape give small numerical differences;
an initial absoluteNLL .01 tolerance was too tight (tracking difference .0149),
so the diagnostic uses relativeNLL<2% and maximum logit difference<.25,not bitwise
identity. This diagnostic tolerance is separate from unchanged final quality gates.
A fresh4-update smoke precedes the corrected pilot; `small-sft-stable-*` records
identify it. Same fixed-shape1200-update design,not an additional tuned training
arm. No resource cap is raised. If numerical or resource failure recurs,stop and
report it rather than continuing an automatic retry loop.

### Evidence-based precision correction

The causal-padding FP16 smoke also failed on its instruction example. A controlled
three-task forward check isolated the problem: unpadded instruction NLL0.28677,
padded FP16 NLL NaN. With the same inputs and FP32 base,all three tasks are finite;
padded/unpadded NLL differs by at most0.0000015 and maximum valid-logit difference
is0.000170. [Diagnostic](records/small-sft-padding-fp32-check.json). Thus the proposed
no-mask change alone was insufficient; neither failed padded attempt trains a
usable checkpoint. Their failed records remain preserved.

This diagnosed precision failure justifies one explicit FP32 variant,not a blind
retry or relaxed finite check. Current `*_small_sft_fixed.py` scripts now write
`small-sft-fp32-*` records and load FP32 parent weights for both training and final
parent/adapter evaluation. Same fixed256 shapes,LoRA,data,schedule,1200 updates,
selection and quality gates. Float precision changes numerical behavior,so compare
only to its own FP32 parent control. Resource caps remain8GiB driver/10GiB RSS/
512MiB swap-growth/45min. First validate4-update FP32 smoke. If that or the full
FP32 run fails,report the blocker; do not queue additional variants automatically.

Current FP32 pilot `small-sft-fp32-pilot-20260926T114704Z` is active; step50
verified at launch closeout with finite losses and~2.74GiB sampled driver.
Automatic completion monitor is alive. Outcome remains pending; use the
[handoff](RESUME.md) and [launch record](records/small-sft-launch.json) for live pointers.

## Completed: useful task gains, story-retention gate failed

The FP32 fixed-shape run completed all1,200 updates in1,147seconds (~19.1min),
followed by256seconds (~4.3min) of final evaluation. Checkpoint1200 was selected by
development loss0.7779 versus0.8386 at600,using no final-set outputs for selection.
Base weights unchanged,adapter weights changed,both checkpoint file hashes verified,
and fresh-process inference fingerprints unchanged. Maximum sampled driver2.735GiB;
system swap decreased16MiB. Earlier FP16/resource failures remain preserved.

| Final metric | Unchanged360M parent | Fine-tuned360M |
| --- | --- | --- |
| Tracking answers | 39/128 | 70/128 |
| Complete tracking worlds | 0/32 | 1/32 |
| Interleaved composition answers | 11/32 | 16/32 |
| Complete interleaved worlds | 0/8 | 0/8 |
| Exact instruction following | 3/32 | 25/32 |
| Stories with full coherence and premise | 6/16 | 4/16 |
| Mean story coherence (0–2) | 1.375 | 1.000 |
| Mean premise preservation (0–2) | 1.6875 | 1.3125 |

Tracking and instruction gates pass; story-retention gate fails because coherence
and premise means each fall. Absolute12/16 story gate also fails. One unblinded
reviewer scored all32 parent/adapter continuations; fantasy and truncation alone
were not errors. Repetition,unexplained object moves and changed goals were errors.
This limited review is not a broad language benchmark. Single seed and familiar
tracking templates also limit generalization claims.

Decision: preserve the adapter as an experimental task-oriented candidate,not an
overall replacement for the parent or the1.7B tracking candidates. It learned more
exact instruction behavior and tracking answers,while prose quality regressed.
Whole-world accuracy remains very low. Lower development story NLL1.6687→1.4702
did not predict better generated stories; checkpoint selection by loss alone missed
this tradeoff. No RL or further training has been started.

Actual exposure:2,400 examples (960 story,960 tracking,480 instruction),293,187 real
input tokens including targets,106,738 supervised answer/EOS tokens,614,400 padded
positions. Story targets contribute~94.4% of supervised tokens despite40% of examples;
each microexample loss was averaged,so token share is not equal loss weighting.
The run did not cover every item in the2,816-example mixture. No full-convergence claim.

[Final decision](records/small-sft-fp32-decision.json),
[all outputs](SMALL_SFT_FP32_SAMPLES.md),
[story review](records/small-sft-fp32-story-review.json),
[training record](records/small-sft-fp32-pilot.json),
[evaluation record](records/small-sft-fp32-evaluation.json).
Training run `small-sft-fp32-pilot-20260926T114704Z`; selected weights in
`adapter-1200/`. Parent and adapter are local/ignored and need separate backup.
No jobs remain running; no commits/pushes; original specialist final test unopened.

Next proposed task: improve the prose targets with reviewed short continuations
that preserve objects and goals while retaining instruction examples,then freeze
fresh evaluation before another bounded run. Do not extend the same mix or add RL
on the assumption that more updates will fix these story errors.
