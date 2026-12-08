# Feasibility

- Tools: uv 0.11.31 (Homebrew), CPython 3.12.13 (fetched by uv), numpy 2.1.3, pytest 8.3.4.
- Install commands used: `uv lock` and `uv sync` in environment/ (2026-12-05). Lockfile: environment/uv.lock.
- Inputs: none downloaded for the run. Instances are generated from seeds per Appendix A of arXiv 2406.00738v2 (PDF sha256 48deaae05439df7b9b0a919ba5d30e68138c9037e7a01b9acb686234478f4ae2). The authors' unlicensed code was read in private/ only; nothing from it is imported or copied.
- Preflight: 12 of 12 unit tests pass (pessimistic Shapley equals brute-force enumeration at N = 6 for all four rewards, the Whittle index makes the arm indifferent, budgets hold, cells are repeatable, the runner refuses an existing output, analysis verdicts).
- Cost measured: one cell (6 policies, 4 trajectories, T = 50) takes about 1.4 s; the 60-cell development slice took 86.2 s. The primary run is 18 seeds by 5 initial states by 4 rewards = 360 cells, about 9 minutes (estimate, unrun), plus the same again for a clean rerun.
- Disk: under 10 MB.
