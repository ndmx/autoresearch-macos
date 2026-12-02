# Direct extraction, sentence validation, and conditional adapter pilot

September28,2026,before evaluation/training. User approved all three improvements.
1.Model returns action/subject/target JSON directly;no numbered choice menu.
2.Rejection-only validator checks exact sentence meaning for the four controlled
forms used by the simulator. It never supplies a corrected event to the model or
silently updates state. Unsupported wording is rejected. This deterministic
parser could solve these narrow sentences itself;validator success is not learning.
3.If the parent still makes any error on32development sentences,train one small
adapter from the original parent using separately generated,checked targets.
If no errors remain,do not manufacture a reason to train;report condition unmet.

Freeze256balanced extraction rows plus32 existing training-origin prose rows,
32development events,64heldout events,20heldout stories and8preservation prompts.
Extraction train/eval entity vocabularies disjoint;development/heldout event prompts
disjoint. Story inputs expose only declared entities,sentences and question object.
No old evaluation answers/traces feed training. Synthetic native rationales state
only the checked action/subject/target,not claimed model reasoning or teacher traces.
All256final targets must agree with independent controlled-grammar validation.
Prose rows retain existing training provenance. Heldout outputs inspected only
after training choices and data freeze;no adaptive revisions or sweeps.

Parent development uses native thinking,4096tokens,response final JSON after native
closing delimiter,temp0.6/top-p0.95/top-k20,seed42. Individual event scores measure
raw model output;validator rejection is never counted as a correct model event.
Story guard stops before applying the first wrong/unsupported/illegal event;no
retry/correction feedback. Full-story answers supplied by simulator,not model.

If triggered:two-update longest-sequence resource smoke,then fresh rank8 q/v LoRA
on28layers,scale2,dropout0.05,FP32adapter,AdamW2e-5,weightdecay0.01,clip1,batch1,
accumulation4,one pass288rows/72updates. Native extraction targets contain checked
synthetic reasoning plus JSON;prose uses nonthinking templates. Loss on assistant
tokens only,max768tokens,no truncation. Never continue smoke or rejected adapters.
Verify frozen base tensors unchanged,adapter changed and saved/reloaded exactly.

After frozen pilot,evaluate parent/adapter on64heldout sentences,20heldout full
stories and8preservation prompts. Native4096token budgets;story40960total/8192context.
Preservation:6objective simple tasks and2prose outputs,manual unblinded review.
Promotion gate:heldout exact events≥60/64,at least2net fixes and≤1regression;
at least18/20fully correct guarded stories;preserve every parent-correct objective
probe and no obvious prose degradation. Tiny preservation set is not a broad
language benchmark. Reject adapter if gates fail. No automatic new candidate.

One GPU process.11GiB MLX active/cache,8GiB RSS,128MiB new swap. Training smoke5min,
pilot45min;each evaluation phase35min. Resource violations stop,not auto-retry.
No original reserved final/confirmation access,weight merging,commits or promotion
without the above evidence. Report model learning,validator rejection and hybrid
system performance separately. All new evaluation data quarantined from training.
