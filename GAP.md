# Gap

## Demonstrated

Raman, Shi and Fang (NeurIPS 2024, arXiv 2406.00738v2) define restless bandits with a global reward that is monotone and submodular in the set of pulled arms. They propose Linear-Whittle and Shapley-Whittle indices and adaptive variants (Iterative, MCTS). On synthetic 2-state arms (transitions from Appendix A, gamma 0.9, K = N / 2, 15 seeds by 5 initial states), Figure 1 shows Shapley-based policies ahead of Linear-Whittle, Vanilla Whittle and Greedy on the non-linear Max and Subset rewards at N = 10, and all index policies close together on the Linear reward. A food rescue dataset (Table 1) is proprietary.

## Reproducible here

The synthetic Figure 1 setting for the index policies: Random, Vanilla Whittle, Greedy, Linear-Whittle and Shapley-Whittle at N = 10, K = 5, all on a laptop CPU with numpy. MCTS, DQN, Optimal and the food rescue table are out of scope at quick depth. A development slice (3 seeds by 5 initial states) reproduced the Shapley-over-Linear ordering on Max and Subset; see BASELINE_FIDELITY.md for the one ordering that did not match (Vanilla Whittle).

## Weakness

Equation 2 sets each arm's Shapley value at the minimum over every state of the other arms. For these rewards that minimum is the case where every other arm is in state 1, so the index is fixed per arm and never sees how many arms are actually active now. The authors' public code instead evaluates the Shapley value at the current joint state. The paper does not compare the two, and the printed normaliser in Equation 2 does not sum to 1 (we read it as a typo).

## Prior work

Not searched (quick depth). Within the paper itself, Iterative Shapley-Whittle already conditions the current-step reward on the arms picked so far, which is the closest existing idea; it does not condition the index on the other arms' states.

## Outcomes

- Useful: the state-conditioned Shapley-Whittle index beats the pessimistic one on Subset with a 95% interval above 0, which would say Equation 2's minimum costs reward.
- Tie: the interval lies inside plus or minus 0.01 normalized reward, which would say the pessimistic simplification is harmless at N = 10.
- Failure: the interval lies below 0, or fewer than 10 of 18 seeds show any difference (inconclusive).
