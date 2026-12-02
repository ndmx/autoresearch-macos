# Five-step tracker expansion: implemented, broad acceptance failed

September28,2026local time; run IDs use September29UTC. User authorized five serial
steps. [Frozen plan and gates](TRACKER_EXPANSION_PROTOCOL.md),
[verified metrics](records/tracker-expansion-results.json),
[CLI usage](TRACKER_SERVICE.md). No weights changed or merged.

| Step | Implemented and measured outcome |
| --- | --- |
| 1. Strict contracts | Reject duplicate JSON keys, non-string fields, reserved/overlapping names, unsupported sentences and hidden answer fields. Preflight runs before generation. |
| 2. Streaming capacity | Six new stories at20/50/100events, each run with seeds42and43:12/12exact executions and680/680events. Largest cases:6people,8objects,5rooms. |
| 3. Rich answers | Typed location/holder queries, explicit unknown versus known-unheld status, and supporting event numbers/sentences. Partial stories expose no final answers. |
| 4. Safe resume | Atomic per-event journals, exclusive writer locks, task/model/core-source binding, validated replay and recorded-token accounting. Both live resume outcomes matched uninterrupted outcomes; one still failed on the same extraction. Completed successful replay used zero model calls. |
| 5. CLI and acceptance | Local CLI built. Only1/4fresh20-event stories completed. Retained extraction64/64. Expanded reliability gate failed; do not promote beyond the previous narrow scope. |

## What failed

Three fresh stories encountered this same extraction error:

- Input: `Belan moves to the front den.`
- Output: `{"action":"move","subject":"Belan","target":"den"}`

`den` is not a declared room. The guard rejected it and did not apply it. These
are three story failures from one repeated prompt-level failure, not three distinct
new error types. The other fresh story completed with all20events,full final state
and all11default query answers correct. Unknown objects stayed unknown.

The scale suite used different entity names and rooms. Its12/12result demonstrates
successful execution on those six stories under two seeds; it does not establish
that arbitrary new names are safe or that twelve independent stories were sampled.
The model receives one sentence and entity declarations. The simulator retains
world state; this is not unaided long-context reasoning by the language model.

## Resume and harness behavior

The first resume demonstration committed five events, then reproduced the same
rejected output as its uninterrupted counterpart after one more accepted event.
The second committed five, resumed the remaining15successfully and reproduced the
same answers and token usage. A subsequent completed replay loaded no model.
Thus2/2outcomes were equivalent, but only1/2resumed stories completed successfully.
CPU tests also cover an injected interruption,changed-task/model refusal,tampered
prefix refusal,exclusive writers and carried token budgets.

The initial acceptance harness incorrectly assumed every resumed result could be
replayed. The CLI correctly refused the failed journal, and the harness stopped.
That failed run and its snapshots were preserved. The working harness now avoids
replaying terminal failures; a separate completion run executed only the previously
unexecuted second resume and64retention checks. It did not retry failed stories,
change model settings,alter training or replace the fresh acceptance cases.

## Evidence and resources

- Scale: `tracker-scale-20260929T024546Z`.
- Original acceptance, preserved failed: `tracker-acceptance-20260929T025942Z`.
- Remaining checks: `tracker-acceptance-completion-20260929T030210Z`.
- 86relevant tests passed together:66previous checks plus20new service checks.
- 802raw model generations audited against stored final text/events and input
  references. Data,run and snapshot hashes verified. No wrong event was applied.
- Peak active GPU memory1.225GiB;max RSS1.321GiB;no new swap. All resource caps respected.
- No new training or adapter modification,reserved final/confirmation access,
  commits,pushes or pending jobs. Runs and journals are local,ignored by Git.

The new software capabilities are usable within their documented boundaries.
Broader model reliability is **not accepted**. Keep the previously accepted adapter
as a narrow candidate and retain rejection-only behavior. Next work,if authorized,
should target literal entity copying with fresh data/protocol,not more story length
or silent conversion of partial names into guessed entities. These failed cases
remain evaluation evidence; do not automatically export them into training.
