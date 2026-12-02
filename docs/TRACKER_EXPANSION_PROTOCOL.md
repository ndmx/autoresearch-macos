# Five-step tracking expansion

Frozen before new model evaluation, September 28, 2026. User authorizes these five
steps serially. Weights remain frozen: Qwen3-1.7B four-bit plus the accepted direct
adapter, SHA256239c48b537946eddb36acbe2a1187342f6ce74c59d3720ac1815cbaead17f8aa.
Original final/confirmation and completed snapshots remain untouched.

1. Strict input/output contracts. Reject duplicate JSON keys, non-string fields,
   reserved/overlapping names, unsupported sentences, extra gold fields. CPU tests
   must show failure before generation or state mutation.
2. Streaming capacity up to100events and8entities per role. Frozen fresh scale
   suite: six stories (two each20/50/100events), entities3/4/6people and4/6/8objects,
   five rooms; sampling seeds42and43, twelve executions,680scheduled events.
   Require at least11/12exact sequences and final snapshots; zero wrong applied
   events. Record rejected stories as failures; no retries or training on outputs.
3. Add typed location/holder/people queries and source-event references. Explicit
   unknown location and unknown versus known-unheld holder status. CPU tests cover
   carried movement,drop,unknown objects and invalid queries; no answer on partial
   stories. Evidence is deterministic supporting history,not model reasoning.
4. Atomic resumable journals. Bind task,model and implementation identity; verify
   saved generations/events by replay. Refuse changed or corrupted journals;
   save each accepted event before advancing. Lock against concurrent writers.
   Interrupt/resume and tamper tests must pass; completed replay requires no model.
5. Local CLI with pinned model hashes, resource limits, structured failures and
   final acceptance. Four fresh20-event stories with new entity pools plus retained
   original64event checks; all query answers against simulator, two actual process
   resume demonstrations. Gate4/4complete fresh stories,64/64retained events,
   2/2resume equivalence,all CPU contract tests. Publish local usage/report only.

Each model run: native thinking4096tokens/response,8192context,40960generated tokens
per story,temperature.6/top_p.95/top_k20. One GPU process,11GiB MLX active/cache,
8GiB RSS,128MiB new swap,20minute cap per scale/acceptance phase. No automatic retry,
sweep or second candidate. Resource failure stops the phase with honest partial
results. Pure infrastructure fixes may be retested; preserve failed run evidence.
Scale failures do not authorize declaring full capacity reliable. Keep old narrow
adapter status distinct from acceptance of expanded workflow. These are system
capability/reliability improvements,not new weight learning or broad NLP progress.
