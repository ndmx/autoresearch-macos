# SmolLM2: three serial steps

September25,2026. User explicitly authorizes three recommended steps executed in order.

1. Diagnose both frozen revised-mix adapters on all128 training questions and64
   existing development questions: greedy24-token answers and target-token NLL,
   grouped by targeted/original event family, location/holder and entity vocabulary.
   Include EOS in loss, mask prompt. No weights change. This reveals fit, not cause.
2. After diagnosis, freeze one bounded response and its success criteria, then
   execute it. No automatic hyperparameter sweep, data search or unbounded training.
3. Independently verify on fresh frozen stories, preserve old controls and assess
   eight broad-story continuations; accept/reject based on predeclared gates and
   document stopping point. No original specialist final test opened.

Diagnostic threshold before output: training-targeted accuracy below90% is incomplete
fit and supports testing additional bounded exposure; >=90% with a >=10 percentage
point held-out gap supports a generalization-focused response instead. Interpret
seeds separately and explain mixed results; do not infer overfitting from one score.
This is a decision aid, not a theorem or proof of an intervention's effectiveness.

Same pinned parent, FP16 MPS, native tokenizer and existing prompts/scorer. Inference
mode. Resource caps8GiB driver,10GiB RSS,512MiB swap growth,30min per process.
Preserve source/data/protocol snapshots and fingerprints; one model at a time.

## Step1 completed; step2 and3 frozen before continuation

Diagnostic training-targeted accuracy43/64(seed42),47/64(seed43); original training
55/64,58/64. Development targeted20/32,25/32. Both training-targeted accuracies below
90% support testing more exposure. This is incomplete fit, not proof that more
updates improve held-out performance; seed43 held-out accuracy even exceeds its
training accuracy on these small, differently composed samples. Target NLL includes
EOS and may look low despite answer errors; do not equate low loss with perfect fit.

Step2: continue each revised-mix80-update adapter for exactly80 more optimizer
updates (160 cumulative), same128 questions and all training hyperparameters.
Fresh AdamW state and restarted seeded data order/dropout stream, because prior
runs did not save optimizer/RNG state. This is a weight continuation, NOT an exact
resume or a clean uninterrupted80-versus160-step experiment. No new data or LR tuning.
Train seeds42/43 serially, one bounded run each. No fresh confirmation generation
until both training runs finish. Original parent remains frozen. Same resource caps.

Step3 confirmation pack:32 entirely new story strings/64 questions,16 original and
16 targeted, each half split shared/unseen vocabulary. Same families/wording, not
new structural/language generalization. All labels independently checked. Freeze
before step2. Compare three controls per seed on identical fresh prompts: original
LoRA, revised80, continued160. Also measure continued targeted-training accuracy/loss
on64 questions, and generate8 broad-story continuations. Greedy24/96 tokens and
unchanged semantic scorer. Do not evaluate original specialist final test.

Per-seed continuation gate, fixed before outputs: targeted fresh accuracy improves
by >=4/32 over revised80 and complete targeted pairs by >=2/8; original-pattern
accuracy drops <=2/32 and complete pairs <=1/8; total fresh accuracy is at least
matched original LoRA. Broad-story retention relative to revised80: full C+P drop
<=1/8 and no rubric mean drop >.25. Both seeds must pass for confirmed promotion.
Training gains alone do not pass. Report old/revised/continued values for both seeds,
not only the best. One unblinded reviewer; confirmation becomes development data
once examined. No further run follows automatically if this intervention fails.

## Completed three steps, in order

All three steps completed. **Keep both160-update adapters as stronger tracking
candidates for this bounded task.** They pass the frozen continuation/retention
gates, with a small observed story-quality cost. No general model default changes.

### 1. Diagnose learning

Frozen revised80 adapters were tested on every128 training question and64 existing
development question, with greedy answers and target-only loss. Model fingerprints
unchanged; all development token sequences match earlier saved outputs exactly.

| Diagnostic | Seed42 | Seed43 |
| --- | --- | --- |
| All training answers |98/128|105/128|
| Original-pattern training |55/64|58/64|
| New-contrast training |43/64|47/64|
| New-contrast development |20/32|25/32|
| New-contrast training token NLL |0.2672|0.1847|
| New-contrast development token NLL |0.4120|0.3003|

Both fail the90% training-fit threshold. Both get only8/16 two-object re-drop
training answers right. This establishes incomplete fit; it does not isolate its
cause or prove extra updates will always generalize. Loss includes EOS and is not
an accuracy score. Full breakdowns by event and question field are saved.

### 2. Apply one bounded response

Each revised adapter receives exactly80 more updates on unchanged data and training
hyperparameters, reaching160 cumulative. Fresh optimizer/RNG/data-order state is
explicitly restarted; old runs lack optimizer state. These are weight continuations,
not exact resumed training or matched uninterrupted160-step runs. No data revision,
learning-rate tuning or checkpoint selection during training. No confirmation
inference until both continuations finish.

Seed42 `smollm2-lora-extend-seed42-pilot-20260926T013831Z-1ef19d` completed116.22seconds;
seed43 `smollm2-lora-extend-seed43-pilot-20260926T014109Z-094e30` completed117.96seconds.
Both update1,572,864 adapters and preserve all1,711,376,384 original parameters.
Serialized tensors exactly match memory. Peak sampled training driver5.128GiB;
process peakRSS3.694/3.699GiB(overlap, do not add). Finite losses/gradients throughout.

### 3. Verify before accepting

Fresh confirmation32 stories/64 questions was frozen before continuation, with
no exact overlap with any previous training/development stories. Same families and
wording, new combinations; half shared/half unseen entity vocabulary. All labels
replayed independently. Matched original/revised/continued adapters evaluated on
identical prompts. Each saved continued adapter is loaded from disk, with fingerprints
unchanged through evaluation. Original specialist final test remains unopened.

| Same fresh confirmation | Original42 | Revised80/42 | Continued160/42 | Original43 | Revised80/43 | Continued160/43 |
| --- | --- | --- | --- | --- | --- | --- |
| All correct answers |49/64|44/64|61/64|51/64|53/64|62/64|
| All complete pairs |6/16|2/16|14/16|5/16|8/16|14/16|
| Original-pattern answers |30/32|26/32|32/32|29/32|31/32|32/32|
| Targeted answers |19/32|18/32|29/32|22/32|22/32|30/32|
| Targeted complete pairs |0/8|0/8|6/8|0/8|1/8|6/8|

Every predeclared tracking gate passes for both seeds: >=4 additional targeted
answers, >=2 additional targeted pairs, preserved original-pattern scores and at
least matched original-adapter total. Do not compare this new set directly with
previous development scores. No seed is discarded. All remaining confirmation
errors are on two-object re-drop cases, so tracking is not universally reliable.

Targeted training fit rises43→60/64 and47→63/64. Target token NLL0.2672→0.2167
and0.1847→0.0125; a few confident mistakes can keep loss high despite more correct
answers. The gains support additional exposure as useful for this recipe, without
proving training duration was the sole cause of previous weakness.

**Story retention has a cost:** full coherence+premise6→5/8 for both seeds. This is
within the predeclared one-case tolerance, not absence of regression. Seed42
G2/C1.875/P1.75 versus2/1.875/1.875 before; seed43 G2/C1.625/P1.75 versus2/1.75/2.
Both pass mean-score tolerances. Some outputs become brief and underdevelop their
goals; injured-bird and promise-repetition issues remain. One unblinded reviewer,
eight prompts, familiar event templates and two seeds limit generalization claims.

Diagnostic run `smollm2-fit-20260926T013336Z` took197.03seconds; confirmation run
`smollm2-confirm-20260926T014320Z` took242.69seconds. Resource caps respected. Highest
sampled driver across the three steps5.239GiB; no excessive swap growth. Before/after
model hashes match for all diagnostic/evaluation passes; training base hashes match,
adapters change. All prior records/scorer/data hashes preserved; no lock changes,
commits/pushes, active jobs, hidden extra training or model-default replacement.

[Diagnostic summary](records/smollm2-fit-summary.json),
[full diagnostic outputs](records/smollm2-fit-outputs.json),
[final decision](records/smollm2-continuation-decision.json),
[all confirmation samples](SMOLLM2_CONTINUATION_SAMPLES.md),
[portable confirmation outputs](records/smollm2-continuation-outputs.json),
[verification metadata](records/smollm2-continuation-verification.json),
[seed42 continuation](records/smollm2-lora-extend-seed42-pilot.json),
[seed43 continuation](records/smollm2-lora-extend-seed43-pilot.json).
Each training run has a6.3MB `adapter/adapter_model.safetensors`; local/ignored,
requires backup and the pinned parent. Old and revised80 checkpoints remain intact.

## Next concrete task

Freeze both continued adapters and test longer mixed-event chains with more
interleaved objects before further training. This probes whether the learned
rules compose beyond these short familiar templates. Keep the observed story
tradeoff visible; do not call these generally improved language models. No such
new test or further training is started by this closeout.
