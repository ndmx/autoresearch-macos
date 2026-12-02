# Eight-event budget diagnostic

September28,2026,before inference. Select exactly the8 response-length failures
from native full-story pilot. Replay ONLY the timed-out event decision with exact
recorded messages,candidate order,original4-bit parent,native thinking,sampling
0.6/top-p0.95/top-k20,seed42. Increase max generation2048→4096;context guard8192
allows unchanged input plus longer output. No reference answer enters prompt.

Record final JSON correctness,completion/length status,target-option presence,
whether new output starts with entire original2048token output,total latency and
incremental time measured after token2048. Same output scoring and native boundary.
A missing correct option due to earlier state corruption is reported separately;
correct abstention does not count as repairing the intended event. No retries.

This reuses known development failures for diagnosis,not fresh accuracy evidence.
Successful event decisions do not repair the rest of their stories. If most
(≥5/8) finish correctly with original prefixes retained,consider a separate
full-story budget experiment. Otherwise do not automatically increase budgets
again. Repeated text is inspected as qualitative evidence,not a defined loop score.

Same guards:11GiB active/cache,8GiB RSS,128MiB new swap,oneGPU,20minutes. Save raw
outputs,cases,source/protocol hashes and result record. Existing snapshots stay
unchanged;no training,reserved-test access,promotion or additional experiments.
