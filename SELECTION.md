# Paper selection

Express depth: two candidates shortlisted from the professor's CV (https://ryanzshi.github.io/cv/, checked 2026-12-05). The first one passed the feasibility gate, so the second was not assessed further. No paper was named or offered by the professor.

## Candidate 1: Global Rewards in Restless Multi-Armed Bandits

- Venue and year: NeurIPS 2024 (CV entry C14; proceedings https://proceedings.neurips.cc/paper_files/paper/2024/hash/2bf9868e940198406713451d7656c981-Abstract-Conference.html)
- Open access: arXiv 2406.00738v2, https://arxiv.org/abs/2406.00738 (27 pages)
- Authors (arXiv source, main.tex): Naveen Raman (Carnegie Mellon University), Zheyuan Ryan Shi (University of Pittsburgh), Fei Fang (Carnegie Mellon University). The professor is second of three authors, with his Pitt affiliation on the paper. The repository README lists two more people (Sean Hudson, Ameesh Kapoor) who are not on the paper.
- Code: https://github.com/naveenr414/food-rescue-rmab, commit 611e2ea614d4837d180b4e73afad7432029fe2b0 (2024-10-09). The README names this paper. No LICENSE file in the repository, so the code is unlicensed: it stays in private/ for reading only, and the mechanism is reimplemented.
- Dependency used by that code for Whittle indices: markovianbandit-pkg 0.4 on PyPI, MIT License (PyPI classifier).
- Data: the synthetic instances are generated from distributions stated in Appendix A (no files needed). The food rescue data is proprietary (paper checklist), so Table 1 is out of scope.
- Feasibility gate:
  - Authorship: pass (professor on the paper with Pitt affiliation).
  - Access: pass (arXiv PDF and LaTeX source).
  - Artifact: partial (code public but unlicensed; reimplement in numpy, read upstream only in private/).
  - Data: pass for the synthetic experiment (generated); fail for food rescue (proprietary).
  - Compute fit: pass. Each arm is a 2-state, 2-action MDP; a Whittle index is a binary search over a 2-state value iteration. The Figure 1 setting is N = 10 arms, budget K = 5, T = 50 steps, gamma = 0.9, 15 seeds by 5 initial states. Index policies (Vanilla Whittle, Linear-Whittle, Shapley-Whittle with 1000 Monte Carlo samples) and Greedy and Random need numpy only. Estimate: under 5 minutes per run on a laptop CPU, so about 10 minutes with the clean rerun. This estimate is unrun. DQN and the full MCTS policies are left out of the primary run.
  - Scale: the effect is shown at N = 10 in the paper itself, so no scaling down is needed.
- Substance scores:
  - Scientific value 22 of 30: a clean formulation (non-separable reward in restless bandits) with stated bounds; the gains over Linear-Whittle depend on how non-linear the reward is.
  - Centrality 20 of 25: food rescue volunteer notification, his main deployed application, though he is not first author.
  - Headroom 15 of 20: the paper's Shapley index takes a minimum over all other-arm states, while the code computes it at the current state; the effect of that choice, and of q, is open.
  - Scale invariance 13 of 15: the paper reports the gap at N = 10 on a CPU-sized problem.
  - Application and fit 8 of 10: numpy only, public method, simulated data.
  - Total 78 of 100.

## Candidate 2: Bandit Data-Driven Optimization

- Venue and year: AAAI 2022 (CV entry C10, https://ojs.aaai.org/index.php/AAAI/article/view/21475)
- Authors (CV): Zheyuan Ryan Shi, Zhiwei Steven Wu, Rayid Ghani, Fei Fang. The professor is first author; the affiliation on the paper was not checked.
- Code, license, data and gate: not assessed, because Candidate 1 passed first (express depth stops at the first pass).

## Chosen paper

Chosen paper: Global Rewards in Restless Multi-Armed Bandits (Raman, Shi, Fang; NeurIPS 2024; arXiv 2406.00738v2).

Why it won: it was the first candidate to pass the gate. The primary result to reproduce is Figure 1, bottom row (N = 10, K = 5): Shapley-Whittle and Iterative Shapley-Whittle beat Linear-Whittle, Vanilla Whittle and Greedy on the non-linear Max and Subset rewards, and the policies stay close on the Linear reward. It runs on simulated data with numpy, well inside the CPU budget. The code has no license, so the reproduction is a separate numpy implementation checked against the paper's definitions, and the upstream code stays in private/.
