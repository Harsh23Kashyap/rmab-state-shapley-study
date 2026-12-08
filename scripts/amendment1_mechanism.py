"""AMENDMENT-1 mechanism recheck: replay all 4 replicates per cell with run_cell's Policy construction.

Reads results/primary/<reward>.jsonl (never writes there). For each cell and replicate, simulates the two
Shapley policies on the replicate's shared uniforms, records each step's arm set and the first step where
they differ, and checks that the 4-replicate mean matches the stored discounted reward.

Usage: python scripts/amendment1_mechanism.py <out_dir>   (out_dir must not exist)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import numpy as np  # noqa: E402
import rmabg  # noqa: E402

A, B = "shapley_whittle", "state_shapley_whittle"
N, K, HORIZON, GAMMA, REPLICATES = 10, 5, 50, 0.9, 4


def replay(inst, policy, init_state, uniforms):
    s = np.array(init_state, dtype=int)
    total, actions = 0.0, []
    for t, u in enumerate(uniforms):
        a = policy.act(s)
        actions.append(a.copy())
        total += GAMMA ** t * rmabg.total_reward(inst, s, a)
        s = (u < inst["P"][np.arange(N), s, a]).astype(int)
    return total, actions


def recheck_cell(cell):
    seed, init, reward = cell["seed"], cell["init"], cell["reward"]
    inst = rmabg.make_instance(seed, N, reward)
    init_state = np.random.default_rng([seed, init, 7]).integers(0, 2, N)
    built = {p: rmabg.Policy(p, inst, K, GAMMA, rng=np.random.default_rng([seed, init, 11])) for p in (A, B)}
    reps, means = [], {A: 0.0, B: 0.0}
    for rep in range(REPLICATES):
        uniforms = np.random.default_rng([seed, init, rep, 13]).uniform(size=(HORIZON, N))
        ta, acts_a = replay(inst, built[A], init_state, uniforms)
        tb, acts_b = replay(inst, built[B], init_state, uniforms)
        div = next((t for t, (x, y) in enumerate(zip(acts_a, acts_b)) if not np.array_equal(x, y)), None)
        reps.append({"replicate": rep, "first_divergence": div, "discounted_a": ta, "discounted_b": tb,
                     "difference": tb - ta})
        means[A] += ta / REPLICATES
        means[B] += tb / REPLICATES
    stored = cell["discounted"]
    match = all(abs(means[p] - stored[p]) <= 1e-9 * max(1.0, abs(stored[p])) for p in (A, B))
    return {"seed": seed, "init": init, "reward": reward, "stored_first_divergence": cell["first_divergence"],
            "replicates": reps, "mean_matches_stored": match,
            "never_diverged_any_replicate": all(r["first_divergence"] is None for r in reps),
            "mean_difference": means[B] - means[A]}


def main(out_dir):
    os.makedirs(out_dir, exist_ok=False)
    summary = {"policies": [A, B], "replicates": REPLICATES, "rewards": {}}
    for reward in rmabg.REWARDS:
        with open(os.path.join(PKG, "results", "primary", f"{reward}.jsonl")) as f:
            cells = [json.loads(line) for line in f]
        rows = [recheck_cell(c) for c in cells]
        with open(os.path.join(out_dir, f"{reward}.jsonl"), "x") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        rep0_none = [r for r in rows if r["stored_first_divergence"] is None]
        never = [r for r in rows if r["never_diverged_any_replicate"]]
        rep_never = [x for r in rows for x in r["replicates"] if x["first_divergence"] is None]
        summary["rewards"][reward] = {k: int(v) for k, v in {
            "cells": len(rows),
            "means_match_stored": sum(r["mean_matches_stored"] for r in rows),
            "replicate0_matches_stored_divergence": sum(
                r["replicates"][0]["first_divergence"] == r["stored_first_divergence"] for r in rows),
            "replicate0_never_diverged_cells": len(rep0_none),
            "of_those_diverged_on_a_later_replicate": sum(not r["never_diverged_any_replicate"] for r in rep0_none),
            "cells_never_diverged_any_replicate": len(never),
            "of_those_nonzero_mean_difference": sum(r["mean_difference"] != 0.0 for r in never),
            "replicate_runs": len(rows) * REPLICATES,
            "replicate_runs_never_diverged": len(rep_never),
            "of_those_nonzero_difference": sum(x["difference"] != 0.0 for x in rep_never),
        }.items()}
    with open(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
