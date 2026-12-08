# Amendment 1: mechanism check failed on the primary run

Date: 2026-12-05. Sealed files are unchanged; results/primary/ is kept as the first run and is not overwritten.

## What happened

The primary run (results/primary/, 360 of 360 cells, exit 0, 4 receipts) passed the Linear negative control (0 of 90 cells diverged, 0 nonzero differences) and Subset (0 of 90 cells never diverged). It failed the mechanism check on two rewards:

- Max: 6 of 90 cells never diverged, and 4 of those 6 have a nonzero reward difference.
- Probability: 14 of 90 cells never diverged, and 11 of those 14 have a nonzero reward difference.

PROTOCOL.md (Failure handling) says the primary verdict is withheld until this is explained in an amendment. It is withheld.

## Primary result as computed (verdict withheld)

Subset, state-conditioned minus pessimistic Shapley-Whittle, 18 seeds: mean +0.0097, 95% interval [+0.0034, +0.0160], half-width 0.0063, 18 of 18 seeds discordant. The interval is above 0, but the half-width misses the pre-registered floor of 0.005, so the sealed rule (scripts/analyze.py) returns "inconclusive". The numerical target was missed on precision even before the mechanism failure.

## Suspected cause (read from code, not yet tested)

In src/rmabg.py, `run_cell` averages the discounted reward over 4 replicates (uniforms keyed on replicate 0 to 3), while `first_divergence` in scripts/run_primary.py replays only replicate 0. A cell can show no divergence on replicate 0 and still diverge on replicates 1 to 3. A second possible cause: `first_divergence` builds its Policy objects without the `rng` that `run_cell` passes, so tie-breaking may differ. Neither cause has been checked by running code.

## Planned fix (unrun)

A new mechanism check that replays all 4 replicates with the same Policy construction as `run_cell`, reading the existing cell files and writing to a new directory results/amendment-1/. The script does not exist yet. The primary numbers above would not change; only the mechanism check would be rerun. If cells still differ without divergence, that is a bug in the simulator and every verdict stays withheld.

## Recheck run (2026-12-05; replaces "Planned fix (unrun)" above)

Script: scripts/amendment1_mechanism.py (sha256 f5da5af91efb5bf59421be4c39d916a4bd652978fc37be77569e18be1755dde3). It reads results/primary/*.jsonl, rebuilds both Shapley policies exactly as `run_cell` does (same `rng`), replays all 4 replicates on their own shared uniforms, and records the first step where the arm sets differ on each replicate. It writes only to results/amendment-1/ (exclusive-create files) and does not change any sealed file or any primary number.

Command: `cd <toolkit> && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python3 -B <pkg>/scripts/amendment1_mechanism.py <pkg>/results/amendment-1`. Log: results/amendment-1.log, exit 0, 17:11:48Z to 17:14:41Z UTC.

First attempt: the same script crashed at its last step (numpy int64 in summary.json, exit 1) after writing all 4 cell files. It is kept with its log in results/amendment-1-attempt-1-crashed/. The fix was a cast to int in the summary; the 4 cell files of both attempts are byte-identical.

Results (results/amendment-1/summary.json):

| Reward | Cells | Replicate-mean matches stored | Never diverged on replicate 0 | Of those, diverged on replicate 1 to 3 | Never diverged on any replicate | Of those, nonzero difference |
|---|---|---|---|---|---|---|
| Linear | 90 | 90 of 90 | 90 | 0 | 90 | 0 |
| Probability | 90 | 90 of 90 | 14 | 11 | 3 | 0 |
| Max | 90 | 90 of 90 | 6 | 4 | 2 | 0 |
| Subset | 90 | 90 of 90 | 0 | 0 | 0 | 0 |

Per replicate run (one replicate of one cell), the never-diverged runs with a nonzero difference are 0 of 360 Linear, 0 of 46 Probability, 0 of 29 Max; Subset has no never-diverged run. Replicate 0's first divergence equals the stored `first_divergence` on 90 of 90 cells for every reward.

Explanation: the first cause holds. The 4 Max and 11 Probability cells flagged in the primary run diverge on a later replicate; the stored field replayed replicate 0 only. The second cause is ruled out: the Shapley policies never read `rng` (only Random does, src/rmabg.py `Policy.act`), and the rebuilt replicate-0 divergence matches the stored value on all 360 cells. No simulator bug was found.

Consequence: with all 4 replicates, the mechanism check passes on Linear, Max and Probability (0 nonzero differences among never-diverged cells) and stays untested on Subset. The protocol's withholding condition is met, so the sealed verdicts in results/primary-analysis.json stand as computed: primary (Subset) inconclusive on precision; Probability secondary "state-conditioned worse"; Max secondary inconclusive. No number changed.
