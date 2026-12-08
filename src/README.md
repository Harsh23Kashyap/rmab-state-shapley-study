# src

rmabg.py: the numpy reimplementation. Arm MDPs and synthetic instances, the four global rewards (Linear, Probability, Max, Subset), Whittle indices by binary search, exact budget-limited Shapley values over all 256 coalitions, and the six policies (Random, Vanilla Whittle, Greedy, Linear-Whittle, pessimistic Shapley-Whittle, state-conditioned Shapley-Whittle). Sealed in results/freeze.json; editing it makes scripts/run_primary.py refuse to run.
