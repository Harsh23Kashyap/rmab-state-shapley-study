# Protocol: state-conditioned versus pessimistic Shapley-Whittle

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal` (results/freeze.json). Only the development slice (seeds 900 to 902) has been run; see results/exposure-ledger.md.

## Question

In restless bandits with a submodular global reward (Raman, Shi and Fang, NeurIPS 2024), does computing each arm's Shapley value at the current joint state, instead of at the minimum over other-arm states as in Equation 2, change the reward the Shapley-Whittle policy collects?

## Hypothesis

On the Subset reward at N = 10, K = 5, state-conditioned Shapley-Whittle collects more normalized reward than pessimistic Shapley-Whittle, because the pessimistic index fixes every other arm at state 1 and so cannot rank arms by their overlap with the arms active now.

## Data

Synthetic instances generated from seeds by src/rmabg.py `make_instance`, following Appendix A: 2-state arms, P(0,0,1) ~ U(0, q) with q = 0.25, the other three transition probabilities ordered as in Appendix A; Subset sets Y_i of size 6 from a universe of 20; m_i ~ U(0, 1) for the other rewards. Per-arm reward s_i / N. Initial states drawn per (seed, initial-state index).

## Evaluation cohort

Seeds 1000 to 1017 (18 seeds) by initial-state indices 0 to 4, for each of the 4 rewards: 90 cells per reward, 360 in total. The rule is fixed now. The development slice (seeds 900, 901, 902) was used before the seal for the baseline and the power check and is not part of the cohort.

## Methods

- Pessimistic Shapley-Whittle (Equation 2): u_i(1) is the budget-limited Shapley value with all other arms in state 1 (equal to the minimum over other-arm states for these rewards, checked by enumeration at N = 6), u_i(0) = 0; Whittle index of the arm MDP with reward s_i / N + a_i u_i(s_i), fixed per arm and state.
- State-conditioned Shapley-Whittle (the extension): the same, but u_i(1) is computed with the other arms at their current states, and the index is recomputed each step (cached by joint state).
- Shapley values are exact over all coalitions of size at most K - 1 = 4, weights renormalised to sum to 1. Whittle indices by 40 bisection steps on the passive subsidy with exact 2-state policy evaluation.
- Also run for context: Random (the normaliser), Vanilla Whittle, Greedy, Linear-Whittle.
- Horizon T = 50, gamma = 0.9. Each cell averages 4 trajectories; all policies in a cell share the same uniform random numbers (common random numbers).

## Control

Pessimistic Shapley-Whittle, the paper's own index with the same information (transitions, reward function, budget) and the same random numbers. Linear-Whittle is reported as the second reference. The Linear reward is a negative control: both Shapley indices are identical there by construction.

## Primary endpoint

Subset reward: the mean over 18 seeds of the seed-level mean (over 5 initial states) of normalized reward, state-conditioned minus pessimistic Shapley-Whittle. Numerical target for "better": 95% interval above 0. Development slice value, for reference only: +0.0135 (3 seeds).

## Analysis plan

- Independent unit: the seed (instance). The 5 initial states within a seed are averaged first, so clustering by seed is built in.
- Method: one-sample t interval on the 18 seed-level differences, t(17, 0.975) = 2.110.
- Precision floor and cohort size (the discriminating-power check, on the development slice): the seed-level SD of the endpoint was 0.0052 on 3 seeds. Taking a conservative SD of 0.01 (about twice that, since 3 seeds give a poor SD estimate), the 95% half-width is 2.110 x 0.01 / sqrt(18) = 0.0050, which meets the floor of 0.005; 17 seeds give 0.0051 and miss it, so 18 is the smallest cohort that clears it. The minimum detectable effect at 80% power is about 2.8 x 0.01 / sqrt(18) = 0.0066, below the development value of 0.0135. The paper's ordering (Shapley-Whittle over Linear-Whittle on Subset, development +0.033, seed SD 0.0086) is resolved at the same size. The design was not changed.
- Discordant-pair floor: at least 10 of 18 seeds with a nonzero difference; otherwise inconclusive.
- Equivalence margin for a tie: plus or minus 0.01 normalized reward (about one third of the development Shapley-over-Linear gap on Subset).
- Verdict rule (scripts/analyze.py): interval above 0, better; below 0, worse; inside plus or minus 0.01, tie; half-width above 0.005 or the discordant floor missed, inconclusive; anything else, inconclusive.
- Seeds: listed under Evaluation cohort; within-cell random numbers come from numpy default_rng keyed on (seed, initial state, replicate).

## Secondary measures

- The same difference and verdict on Max and Probability (no direction predicted; development values were -0.0064 and -0.0035).
- Shapley-Whittle minus Linear-Whittle on each reward (the paper's ordering).
- Mean normalized reward of every policy on every reward.
- Mechanism check: the first step at which the two Shapley policies choose different arm sets, per cell. Prediction: every cell where they never diverge has a zero reward difference, and the Linear reward has no divergence at all.

## Costs

About 1.4 s per cell on a laptop CPU, so about 9 minutes for the 360 cells (estimate from the development slice, 86.2 s for 60 cells), and the same for the clean rerun. No GPU, no network.

## Rerun tolerance

The code is deterministic given seeds. A clean rerun must reproduce every per-cell discounted reward to within 1e-9 relative; any larger difference is a failure of the run, not noise.

## Failure handling

A crashed or timed-out worker keeps its partial JSONL and gzip receipt; the run is not overwritten. A fix goes into AMENDMENT-1.md and a new run directory, with the reason. A mechanism-check failure (a reward difference without divergence, or divergence on Linear) means a bug: the primary verdict is withheld until it is explained in an amendment.

## Validation scope

Validates one design choice (the minimum in Equation 2) for index policies at N = 10, K = 5, q = 0.25 on synthetic instances. Says nothing about Iterative or MCTS variants, other N, K or q, or the food rescue data. The baseline did not match the paper's Vanilla Whittle ordering on Max and Probability (BASELINE_FIDELITY.md), which limits how far our absolute levels can be compared with Figure 1.

## Unrun

- The primary run: `cd <workspace>/toolkit && python3 -m prt heavy -- uv run --project ./environment python ./scripts/run_primary.py ./results/primary`
- The analysis: `uv run --project environment python scripts/analyze.py results/primary`
- Iterative, MCTS, DQN and Optimal policies; q sweep; the Vanilla Whittle discrepancy investigation.
