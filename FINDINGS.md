# Findings

Study: does computing the Shapley value at the current joint state, instead of at the pessimistic setting of Equation 2, change the reward the Shapley-Whittle policy collects? Source: Raman, Shi and Fang, "Global Rewards in Restless Multi-Armed Bandits", NeurIPS 2024 (arXiv 2406.00738). Setting: synthetic instances, N = 10 arms, K = 5, gamma 0.9, T = 50, q = 0.25, reward normalized by the Random policy. Code is a numpy reimplementation, not the authors' code.

## Primary result

On the Subset reward, state-conditioned minus pessimistic Shapley-Whittle over 18 seeds (5 initial states each, 90 cells): mean +0.0097 normalized reward, 95% interval [+0.0034, +0.0160], half-width 0.0063, 18 of 18 seeds with a nonzero difference. The interval is above 0, but the half-width is above the pre-registered precision floor of 0.005, so the sealed rule returns inconclusive. The pre-registered mechanism check first failed and was then explained by AMENDMENT-1 (below), so this verdict stands: inconclusive. The interval points to a small gain on Subset, but the run was not precise enough to call it.

## Control beside it

- Pessimistic Shapley-Whittle (the paper's index) mean on Subset: 1.4082; state-conditioned: 1.4179; Linear-Whittle: 1.3611; Random: 1.0.
- Negative control, Linear reward: the two Shapley indices are identical by construction. Difference 0.0000 on 18 of 18 seeds, 0 of 90 cells diverged. Passed.
- The paper's ordering, Shapley-Whittle minus Linear-Whittle: Subset +0.0471 [+0.0268, +0.0675]; Max +0.0254 [+0.0165, +0.0342]; Probability +0.0121 [+0.0067, +0.0176]. All three intervals are above 0, in the paper's direction, but each half-width is above 0.005, so the rule calls each inconclusive.

## Secondary measures

- Probability: state-conditioned minus pessimistic -0.0070 [-0.0108, -0.0031], half-width 0.0038; the rule says state-conditioned worse.
- Max: -0.0113 [-0.0171, -0.0055], half-width 0.0058; the rule says inconclusive.
- On the primary cohort, Vanilla Whittle sits below Linear-Whittle and Shapley-Whittle on Max (1.1010 against 1.1145 and 1.1398) and on Probability (1.1004 against 1.1123 and 1.1244), as in the paper. On the 3-seed development slice it had been above both on those two rewards.

## What failed first, and AMENDMENT-1

The mechanism check predicted that a cell where the two Shapley policies never choose different arm sets has zero reward difference. It held on Linear (90 of 90 cells never diverged, 0 nonzero) and was untested on Subset (0 of 90 cells never diverged). It failed on Max (6 of 90 cells never diverged, 4 of those 6 have a nonzero difference) and on Probability (14 of 90 never diverged, 11 of 14 nonzero). The divergence field in the cell files replays replicate 0 only, while each cell's reward averages 4 replicates.

AMENDMENT-1 recheck (scripts/amendment1_mechanism.py, results/amendment-1/summary.json, exit 0): replaying all 4 replicates with the run's own policy construction, every one of the 15 flagged cells (4 Max, 11 Probability) diverges on replicate 1, 2 or 3. Cells that never diverge on any replicate: Linear 90, Max 2, Probability 3, Subset 0; 0 of them have a nonzero difference. The replicate means match the stored rewards on 360 of 360 cells, and replicate 0's divergence matches the stored field on 360 of 360. The second suspected cause (policies built without the random generator) is ruled out: the Shapley policies never use it. A first attempt of the recheck crashed while writing its summary (exit 1) and is kept in results/amendment-1-attempt-1-crashed/; its cell files are byte-identical to the final run. The mechanism check now passes on Linear, Max and Probability and is untested on Subset.

## Checks that passed

- A separately written validator recomputed the endpoint and verdicts from the raw cell files: 53 of 53 checks pass, 9 of 9 planted corruptions rejected, same primary value +0.00972 [+0.00342, +0.01602].
- A clean rerun reproduced 4320 of 4320 values with a maximum relative difference of 0.0. It also reproduces the replicate-0 divergence field, as expected for deterministic code.

## Limits

- One design choice tested, for index policies only, at N = 10, K = 5, q = 0.25 on synthetic instances. Nothing about Iterative or MCTS variants, other sizes, or the food rescue data.
- q = 0.25 is taken from the released code's default; the paper's Figure 1 value was not confirmed.
- The validator recomputes the mechanism counts as defined on replicate 0; the 4-replicate recheck is a separate script, not covered by the validator.
- We read the normaliser in Equation 2 as a typo and renormalised the Shapley weights to sum to 1.
- The precision floor was set from a 3-seed development slice; the observed seed SD on the endpoint (0.0127) was above the 0.01 assumed.

## Unrun

- Iterative, MCTS, DQN and Optimal policies; a q sweep; the development-slice Vanilla Whittle discrepancy.
