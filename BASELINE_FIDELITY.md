# Baseline fidelity

Written on 2026-12-05 before the baseline ran. The Verdict section was added after the run.

## Reported

Figure 1, bottom row (N = 10, K = 5), arXiv 2406.00738v2 page 7. Normalized reward (discounted reward divided by the Random policy's), mean over 15 seeds by 5 initial states. Values read from the rendered figure, about 0.01 to 0.02 reading error:

- Linear: Vanilla Whittle about 1.23, Greedy about 1.60, Linear-Whittle and Shapley-Whittle about 1.78 to 1.80.
- Probability: Vanilla about 1.12, Greedy about 1.10, Linear-Whittle about 1.14, Shapley-Whittle about 1.17.
- Max: Vanilla about 1.12, Greedy about 1.10, Linear-Whittle about 1.14, Shapley-Whittle about 1.20.
- Subset: Vanilla about 1.16, Greedy about 1.26, Linear-Whittle about 1.28, Shapley-Whittle about 1.32.

The authors release code but no result files, logs or checkpoints, so there is no released-output replay. This is the smallest baseline that can show the reported ordering, on a development slice only.

## Ours

- Separate numpy implementation (src/rmabg.py) from the paper text. The upstream code is unlicensed and was only read.
- Development slice: seeds 900, 901 and 902 by 5 initial states = 15 cells per reward, 4 rewards. These seeds are never used for the evaluation cohort.
- Horizon T = 50, gamma = 0.9, q = 0.25 (the paper text does not state q for Figure 1; 0.25 is the default in the authors' code).
- Shapley values are computed exactly over all 256 coalitions of size at most 4, not by 1000 Monte Carlo samples. The weights follow Equation 2 renormalised to sum to 1 (see the docstring of `_coalitions` for the reading of the printed normaliser).
- The minimum over other-arm states in Equation 2 is taken at "all other arms in state 1", which a unit test checks by enumeration at N = 6 for all four rewards.
- Each cell averages 4 trajectories that share random numbers across policies (common random numbers). The paper does not say how many trajectories each cell uses.
- Policies run: Random, Vanilla Whittle, Greedy, Linear-Whittle, Shapley-Whittle. Iterative, MCTS, DQN and Optimal are not run.

## Tolerance

Stated before running. The baseline passes if, on the development slice means:

1. Linear reward: Linear-Whittle and Shapley-Whittle each exceed Vanilla Whittle by at least 0.20 and are within 0.05 of each other.
2. Max reward: Shapley-Whittle is at least Linear-Whittle, and both exceed Greedy.
3. Subset reward: Shapley-Whittle is at least Linear-Whittle.
4. Absolute values within 0.15 of the reported value for Linear-Whittle and Shapley-Whittle on each reward. This is loose because 15 cells is a small slice and q is an assumption.

Ordering items 1 to 3 decide the verdict. Item 4 is recorded but a miss on it alone does not fail the baseline; it is reported as a level difference.

## Verdict

Filled after the run, below.

Run on 2026-12-05 (actual local execution, development slice only): `scripts/dev_slice.py`, 60 cells (15 per reward), 86.2 s wall clock, output in results/dev-slice/ (cells.jsonl, summary.json, timing.json, and the log results/dev-slice.log).

Means over 15 cells (normalized reward):

| Reward | Vanilla | Greedy | Linear-Whittle | Shapley-Whittle | Reported LW / SW |
|---|---|---|---|---|---|
| Linear | 1.293 | 1.635 | 1.794 | 1.794 | about 1.78 to 1.80 / same |
| Probability | 1.151 | 1.085 | 1.134 | 1.142 | about 1.14 / 1.17 |
| Max | 1.186 | 1.073 | 1.141 | 1.154 | about 1.14 / 1.20 |
| Subset | 1.055 | 1.352 | 1.388 | 1.421 | about 1.28 / 1.32 |

- Item 1 (Linear): pass. Linear-Whittle exceeds Vanilla by 0.50; Linear-Whittle and Shapley-Whittle are identical, as expected when the Shapley value equals m_i.
- Item 2 (Max): pass. Shapley-Whittle minus Linear-Whittle is +0.013 (cell SD 0.013, 14 of 15 cells nonzero); both exceed Greedy.
- Item 3 (Subset): pass. Shapley-Whittle minus Linear-Whittle is +0.033 (15 of 15 cells nonzero).
- Item 4 (levels): all eight Linear-Whittle and Shapley-Whittle values fall within 0.15 of the reported ones. The largest gaps are Subset (+0.11 and +0.10) and Max Shapley-Whittle (-0.046).

Verdict: within tolerance on the three ordering items. One discrepancy outside what the tolerance covered: Vanilla Whittle beats Linear-Whittle and Shapley-Whittle on Max (1.186 against 1.154) and on Probability (1.151 against 1.142), while the paper shows Vanilla below both. Not resolved at quick depth; candidate causes are q = 0.25 (an assumption), the trajectory count per cell, and the 15-cell slice. Vanilla is not part of the extension's endpoint, so the design goes ahead with this recorded.
