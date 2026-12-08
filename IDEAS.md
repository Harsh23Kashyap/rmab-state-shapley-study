# Ideas

## Candidates

1. State-conditioned Shapley-Whittle: compute the budget-limited Shapley value of each active arm at the current joint state instead of the minimum over other-arm states, recompute the Whittle index every step. Cheap (256 coalitions per arm, cached by joint state) and directly tests the choice in Equation 2.
2. Sensitivity of the Shapley-over-Linear gap to q (the transition parameter, not stated for Figure 1): rerun the baseline ordering at q in {0.1, 0.25, 0.5}. The paper's appendix already varies q for MCTS, so this mostly repeats it.
3. Shapley weights as printed versus renormalised: the printed normaliser scales every u_i by the same constant, which changes the balance against the per-arm reward s_i / N. Useful as a fidelity note, weaker as a hypothesis.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: the source paper itself, whose Iterative Shapley-Whittle conditions on arms already chosen at the current step (Section 5). Its public code computes Shapley values at the current state, so candidate 1 may match what the authors ran; the comparison against Equation 2 is what is not reported.

## Chosen hypothesis

Candidate 1. Mechanism: under a submodular reward, an arm's marginal gain shrinks as more other arms are active. The pessimistic index fixes every other arm at state 1, so it undervalues an active arm when few others are active and cannot rank arms by how much they overlap with the arms that are active now. Conditioning on the current state removes that bias.

Prediction on the Subset reward, where overlap between the sets Y_i varies across arms: state-conditioned Shapley-Whittle minus pessimistic Shapley-Whittle, averaged over seeds, is above 0. Outcomes told apart: interval above 0 (better), inside plus or minus 0.01 (tie), below 0 (worse), too few discordant seeds (inconclusive). Mechanism check: in every cell where the two policies never choose different arm sets, their rewards must be equal; and the difference should come from cells where they diverge. The Linear reward is a negative control where the two indices are identical by construction.
