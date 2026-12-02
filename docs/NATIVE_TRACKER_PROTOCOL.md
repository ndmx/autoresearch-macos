# Native-thinking guided tracker full-story validation

September28,2026,before inference.20 fresh controlled stories(seed928904),four
patterns:carry,drop-and-leave,second-person pickup after drop,and another object's
movement as distraction. Two people,three rooms,two objects per story.165 total
events expected; all four move/place/pick_up/drop types represented. No exact
story/event-sequence overlap with earlier guided/interface evaluations permitted.

Paired same-story guided workflows:thinking disabled and thinking enabled,both
sampled0.6/top-p0.95/top-k20,seed42 per event. Same original hash-checked4-bit parent,
no adapters.2048tokens per event,20480per story,4096context. Stop an episode on
truncation,unfinished thinking,malformed final JSON or invalid event selection.
Thinking final JSON comes only after native closing delimiter; no JSON repair,
retry,hidden fallback or reference labels/events passed into inference. Generation
records preserve full text and exact messages. Host initializes state and applies
model-selected legal events; simulator supplies final location.

Primary:correct final location/20,complete correct event sequences/20,event fidelity
by action,selected-event count,unprocessed events,abstentions and protocol failures.
Matched fixes/regressions,tokens,latency and memory. Count every scheduled story;
never drop failures. Host legal-event validation is not semantic verification.
Reference labels are used only after inference for scoring.

Provisional gate:thinking≥18/20 final answers AND≥18/20 exact event sequences,
netgain≥2 over matched nonthinking and at most1 regression. No broad language,
learned tracking or general-intelligence claim regardless of outcome. Controlled
wording and four reused abstract patterns limit generalization; no confidence
claim from20examples. Different actual compute is a cost to report,not hide.

Freeze tasks,source hashes and protocol before loading. One GPU process,11GiB
MLX active/cache,8GiB RSS,128MiB new system swap,30minute total cap. Stop whole job
on resource violation. No adaptive reruns. Development-only,excluded from future
training. Original final/confirmation untouched. No weight updates or promotion
without reading results. Preserve all preceding snapshots unchanged.
