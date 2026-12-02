# Project-memory resource amendment

September 30, 2026. User explicitly requested increasing the128MiB limit after
the integration pilot stopped. New project-memory CLI/evaluation runs allow
512MiB of system-wide swap growth from engine startup. This is not a512MiB RAM
allocation. The11GiB MLX,8GiB RSS and20-minute guards are unchanged.

The shared runtime now accepts a validated max_swap_growth_mib parameter;
other callers retain the128MiB default. Both project-memory entry points pass512
explicitly and report the configured value. Future evaluation snapshots include
this amendment and the changed runtime. Original frozen protocol, inputs and
partial run remain intact; this amendment supersedes only the swap allowance for
future project-memory execution. No inference is launched by this configuration
change. A continuation must still preserve completed slots and record this changed
resource allowance; do not restart the full pilot over existing outputs.


## October1,2026 — user-authorized2.5GiB allowance

User said "Ignore the limit or make it 2.5Gib" after the failed restart.
Use2560MiB (2.5GiB) maximum system-wide swap growth for project-memory CLI and
evaluation/continuation. This supersedes512MiB for new executions. Keep MLX11GiB,
RSS8GiB and20-minute guards, frozen prompts/data/scoring and same model/seed.
Resume the45 unfinished slots from the original3 completed results. The separate
512MiB attempt produced no completed outputs and remains preserved. No automatic
retry or further limit increase if this authorized attempt fails.
