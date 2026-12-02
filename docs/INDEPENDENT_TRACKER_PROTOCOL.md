# Three independent tracker improvements

September29,2026. Freeze before training or new model evaluation. User authorized
all three: constrained decoding; copying-focused adapter; historical queries.
No changes to original reserved final/confirmation, old snapshots or old adapter.

A: accepted direct-event adapter, ordinary native decoding (baseline).
B: same weights with final-answer token constraints. Native thinking is unchanged.
A trie contains ALL schema/role-valid events from declared entities, encoded in
canonical JSON, followed by EOS. Activate only after native </think>. No sentence
parser, gold event, world state or tool feedback chooses trie candidates. Score
semantic exactness separately from schema validity. This changes inference only.
C: separate copy of accepted adapter, trained further and evaluated with ORDINARY
decoding. No constraints, no combination arm and no checkpoint selection by test.

Freeze384new balanced compound-name extraction examples,128old training extraction
examples and32old training-origin prose:544rows,one pass136updates. New extraction
names/phrases disjoint from new evaluation pools. No old failed/evaluation traces
feed training. Native synthetic rationales restate checked event fields;assistant
loss only. Existing rank8q/v LoRA28layers,scale2,dropout.05,FP32parameters,
AdamW2e-5,weightdecay.01,clip1,accum4,batch1,max768tokens,no truncation. Two-update
longest-example smoke;fresh reload of accepted adapter for pilot,never smoke
continuation. Verify frozen base unchanged,adapter changed,saved tensors exact.

All three arms:96fresh events,64old heldout retention events,4fresh20-event stories,
and existing6objective+2prose preservation prompts. New dataset seeds3101(train),
3102(events),3200..3203(stories);sampling seed42,thinking enabled,temp.6/p.95/k20,
4096tokens/response,8192context,40960/story. Run arms serially,one GPU process.
For B/C independently: fresh>=94/96,at least2net fixes,<=1regression against A,
preserve all A-correct retention/objective cases,4/4complete exact stories,and no
obvious degradation in unblinded review of2prose samples. B applies constraints only
to extraction,never to prose/arithmetic. If baseline ceiling prevents gain gate,
report inconclusive gain rather than manufacture harder post-hoc tests. Do not
promote failed candidates or automatically launch another training candidate.

Historical queries: separate read-only tool over validated journal prefixes.
Location/holder at eventN or immediately before eventN;previous distinct known
holder before a specified person's latest observed pickup. Event0is initial
unknown state. Reject references beyond committed prefix;return supporting event
numbers. No inference,training,writeback or changes to other branches required.
Test drops,carrier motion,repeated handoffs,unknown states and corrupt journals.

Caps11GiBMLX,8GiBRSS,128MiBnew swap;smoke5min,pilot45min,each evaluation arm20min.
No automatic retry on resource failure. Preserve failed runs and report limitations.
All new evaluation data marked nontraining. Integration flags remain explicit;
original CLI/default model behavior and old journals remain unchanged.
