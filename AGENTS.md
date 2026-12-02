# AutoResearch session entry point

Read `docs/RESUME.md` before choosing work. It holds the current goal, decisions,
verified stopping point, and next task. Read `docs/STRUCTURE.md` for file ownership,
`docs/GUIDE.md` for commands, and `program.md` before proposing experiments.
Use `docs/PROJECT.md` for chronology and `docs/records/` plus `runs/` for evidence.

## Working agreement

The user is teaching themselves computer science by building a model and wants a
useful model eventually. Work through **understand → predict → build → measure →
explain**. Explain the relevant code and hypothesis, make a bounded change, and
show what the evidence establishes. Give the user opportunities to predict and
modify examples; do not assume that an implemented lesson has been learned.

Current focus is the miniature-world lesson, then a measurable specialist.
The broader code/math/Bible/conversation experiment remains available. Do not
silently switch the focus back to hyperparameter search or launch a long series
of runs. Follow the user's current request when it changes this plan.

Keep work within this repository; leave sibling `orchestra_ai` alone. Do not
modify completed run snapshots. Do not delete user-supplied source data or weights
as cleanup. Do not commit, push, or publish unless requested. Use subagents only
when explicitly requested by the user or applicable instructions.

## Session closeout

After meaningful work, update `docs/RESUME.md` with the actual stopping point,
verification, outstanding limitations, and one concrete next task. Append a dated
entry to `docs/PROJECT.md`. Update the guide if commands change. Keep these files
consistent rather than copying full histories into each one.

Verify current files and results before relying on an older status. Distinguish
planned work from implemented work and simulator output from model output.
