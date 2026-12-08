"""Restless bandits with global rewards (RMAB-G): instances, index policies and a simulator.

Separate numpy implementation of the setting in Raman, Shi and Fang, "Global Rewards in Restless
Multi-Armed Bandits" (NeurIPS 2024, arXiv 2406.00738v2), written from the paper text.
"""
import itertools
import math

import numpy as np

REWARDS = ("linear", "probability", "max", "subset")


def make_instance(seed, n, reward, q=0.25, universe=20, set_size=6):
    """Transitions and reward parameters per Appendix A. P[i, s, a] is the probability of moving to state 1."""
    rng = np.random.default_rng(seed)
    p001 = rng.uniform(0, q, n)
    p101 = rng.uniform(p001, 1)
    p011 = rng.uniform(p001, 1)
    p111 = rng.uniform(np.maximum(p101, p011), 1)
    P = np.zeros((n, 2, 2))
    P[:, 0, 0], P[:, 1, 0], P[:, 0, 1], P[:, 1, 1] = p001, p101, p011, p111
    inst = {"n": n, "reward": reward, "P": P, "m": rng.uniform(0, 1, n), "sets": None}
    if reward == "subset":
        inst["sets"] = np.zeros((n, universe), dtype=bool)
        for i in range(n):
            inst["sets"][i, rng.choice(universe, set_size, replace=False)] = True
    return inst


def global_reward(inst, members):
    """R_glob of the set of arms that are both pulled and in state 1. `members` is a boolean array (..., n)."""
    members = np.asarray(members, dtype=bool)
    kind, m = inst["reward"], inst["m"]
    if kind == "linear":
        return (members * m).sum(-1)
    if kind == "probability":
        return 1 - np.prod(1 - members * m, axis=-1)
    if kind == "max":
        return (members * m).max(-1)
    if kind == "subset":
        return (members[..., :, None] & inst["sets"]).any(-2).sum(-1).astype(float)
    raise ValueError(kind)


def total_reward(inst, state, action):
    n = inst["n"]
    return global_reward(inst, state.astype(bool) & action.astype(bool)) + state.sum() / n


def _coalitions(others, max_size):
    """All subsets of `others` with at most max_size members, and the Shapley weight of each.

    Weights are k!(N-k-1)!/N! renormalised to sum to 1 over sizes 0..K-1: the printed Equation 2 divides by
    N!/(N-K)!, which makes the weights sum to K(N-K)!/N rather than to K/N, so we read it as a typo and use
    the expected marginal gain of arm i over a uniformly random ordering, conditioned on arm i landing in
    the first K positions.
    """
    n = len(others) + 1
    rows, weights = [], []
    for k in range(max_size + 1):
        w = math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n)
        for combo in itertools.combinations(others, k):
            rows.append(combo)
            weights.append(w)
    weights = np.array(weights)
    return rows, weights / weights.sum()


def shapley_value(inst, i, active_others, k_budget):
    """Budget-limited Shapley value of arm i in state 1, given which other arms are in state 1."""
    n = inst["n"]
    others = [j for j in range(n) if j != i]
    rows, w = _coalitions(others, k_budget - 1)
    base = np.zeros((len(rows), n), dtype=bool)
    for r, combo in enumerate(rows):
        base[r, list(combo)] = True
    base &= np.asarray(active_others, dtype=bool)[None, :]
    with_i = base.copy()
    with_i[:, i] = True
    return float(w @ (global_reward(inst, with_i) - global_reward(inst, base)))


def shapley_pessimistic(inst, k_budget, brute_force=False):
    """u_i(1) of Equation 2: the minimum over other-arm states. u_i(0) is 0 because R_glob only counts active arms.

    For the four rewards here R_glob depends only on the active pulled set and is monotone submodular, so each
    marginal gain is smallest when every other arm is in state 1; brute_force=True checks that by enumeration.
    """
    n = inst["n"]
    out = np.zeros(n)
    for i in range(n):
        if brute_force:
            vals = []
            for bits in itertools.product([0, 1], repeat=n - 1):
                s = np.insert(np.array(bits, dtype=bool), i, True)
                vals.append(shapley_value(inst, i, s, k_budget))
            out[i] = min(vals)
        else:
            out[i] = shapley_value(inst, i, np.ones(n, dtype=bool), k_budget)
    return out


def linear_marginal(inst):
    """p_i(1) = R_glob of arm i alone (Linear-Whittle); p_i(0) = 0."""
    return global_reward(inst, np.eye(inst["n"], dtype=bool))


def _q_values(P, r, lam, gamma):
    """Exact Q-values of the 2-state arm MDP with passive subsidy lam, for many arms at once.

    P: (n, 2, 2) probability of next state 1, r: (n, 2, 2) reward for (state, action), lam: (n,).
    """
    n = P.shape[0]
    best_v = np.full((n, 2), -np.inf)
    for pol in itertools.product([0, 1], repeat=2):
        idx = np.array(pol)
        p1 = P[:, [0, 1], idx]
        rr = r[:, [0, 1], idx] + lam[:, None] * (idx == 0)
        T = np.stack([1 - p1, p1], axis=-1)
        A = np.eye(2)[None] - gamma * T
        v = np.linalg.solve(A, rr[..., None])[..., 0]
        better = v.sum(1) > best_v.sum(1)
        best_v[better] = v[better]
    cont = gamma * (P * best_v[:, None, None, 1] + (1 - P) * best_v[:, None, None, 0])
    q = r + cont
    q[:, :, 0] += lam[:, None]
    return q


def whittle_index(P, bonus, n_total, gamma=0.9, states=None, iters=40):
    """Whittle index of each arm at its state, for per-arm reward s/N + a * bonus(s).

    bonus: (n, 2) extra reward for pulling in each state. Bisection on the passive subsidy.
    """
    n = P.shape[0]
    states = np.zeros(n, dtype=int) if states is None else np.asarray(states, dtype=int)
    r = np.zeros((n, 2, 2))
    r[:, 1, :] += 1.0 / n_total
    r[:, :, 1] += bonus
    lo, hi = np.full(n, -5.0), np.full(n, 5.0 + bonus.max())
    rows = np.arange(n)
    for _ in range(iters):
        mid = (lo + hi) / 2
        q = _q_values(P, r, mid, gamma)
        active_better = q[rows, states, 1] > q[rows, states, 0]
        lo = np.where(active_better, mid, lo)
        hi = np.where(active_better, hi, mid)
    return (lo + hi) / 2


class Policy:
    def __init__(self, name, inst, k_budget, gamma=0.9, rng=None):
        self.name, self.inst, self.k, self.gamma = name, inst, k_budget, gamma
        self.rng = rng
        n = inst["n"]
        zeros = np.zeros(n)
        if name in ("vanilla", "linear_whittle", "shapley_whittle"):
            u1 = {"vanilla": zeros, "linear_whittle": linear_marginal(inst),
                  "shapley_whittle": shapley_pessimistic(inst, k_budget)}[name]
            bonus = np.stack([zeros, u1], axis=1)
            self.table = np.stack([whittle_index(inst["P"], bonus, n, gamma, np.full(n, s)) for s in (0, 1)], 1)
        self._cache = {}

    def act(self, state):
        n, k = self.inst["n"], self.k
        if self.name == "random":
            chosen = self.rng.choice(n, k, replace=False)
        elif self.name == "greedy":
            score = linear_marginal(self.inst) * state
            chosen = np.argsort(-score, kind="stable")[:k]
        elif self.name == "state_shapley_whittle":
            key = tuple(state.tolist())
            if key not in self._cache:
                u1 = np.array([shapley_value(self.inst, i, state, k) for i in range(n)])
                bonus = np.stack([np.zeros(n), u1], axis=1)
                self._cache[key] = whittle_index(self.inst["P"], bonus, n, self.gamma, state)
            chosen = np.argsort(-self._cache[key], kind="stable")[:k]
        else:
            idx = self.table[np.arange(n), state]
            chosen = np.argsort(-idx, kind="stable")[:k]
        a = np.zeros(n, dtype=int)
        a[chosen] = 1
        return a


def simulate(inst, policy, init_state, uniforms, gamma=0.9):
    """Discounted reward over len(uniforms) steps. uniforms (T, n) are shared across policies (common random numbers)."""
    s = np.array(init_state, dtype=int)
    total = 0.0
    for t, u in enumerate(uniforms):
        a = policy.act(s)
        total += gamma ** t * total_reward(inst, s, a)
        p1 = inst["P"][np.arange(inst["n"]), s, a]
        s = (u < p1).astype(int)
    return total


POLICIES = ("random", "vanilla", "greedy", "linear_whittle", "shapley_whittle", "state_shapley_whittle")


def run_cell(seed, init_idx, reward, n=10, k=5, horizon=50, gamma=0.9, q=0.25, replicates=1, policies=POLICIES):
    """One (seed, initial state) cell: discounted reward per policy averaged over replicates, and ratio to Random."""
    inst = make_instance(seed, n, reward, q=q)
    rng = np.random.default_rng([seed, init_idx, 7])
    init_state = rng.integers(0, 2, n)
    sums = {p: 0.0 for p in policies}
    built = {p: Policy(p, inst, k, gamma, rng=np.random.default_rng([seed, init_idx, 11])) for p in policies}
    for rep in range(replicates):
        uniforms = np.random.default_rng([seed, init_idx, rep, 13]).uniform(size=(horizon, n))
        for p in policies:
            sums[p] += simulate(inst, built[p], init_state, uniforms, gamma) / replicates
    norm = {p: sums[p] / sums["random"] for p in policies} if "random" in policies else {}
    return {"seed": seed, "init": init_idx, "reward": reward, "discounted": sums, "normalized": norm}


def first_divergence(inst, name_a, name_b, k, init_state, uniforms, gamma=0.9):
    """First step at which two policies choose different arm sets on shared random numbers, or None."""
    pa, pb = Policy(name_a, inst, k, gamma), Policy(name_b, inst, k, gamma)
    s = np.array(init_state, dtype=int)
    for t, u in enumerate(uniforms):
        a, b = pa.act(s), pb.act(s)
        if not np.array_equal(a, b):
            return t
        s = (u < inst["P"][np.arange(inst["n"]), s, a]).astype(int)
    return None
