"""Independent validator for the primary run (stdlib only, no producer imports).

Rebuilds from the raw JSONL cells, PROTOCOL.md and the paper's metric (reward divided by the
Random policy's reward): normalized values, the primary endpoint, every secondary difference,
the verdicts, the mechanism counts, the cohort membership and order, and the hashes.
Then plants corruptions in memory and confirms each one is rejected.

Usage: python3 validate/validate_primary.py <run_dir> <analysis_json> <out_json>
"""
import copy
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REWARDS = ("linear", "max", "probability", "subset")
POLICIES = ("random", "vanilla", "greedy", "linear_whittle", "shapley_whittle", "state_shapley_whittle")
SEEDS = list(range(1000, 1018))  # PROTOCOL.md, Evaluation cohort
INITS = list(range(5))
T975_17 = 2.110  # PROTOCOL.md, Analysis plan
FLOOR, MARGIN, DISCORDANT_FLOOR = 0.005, 0.01, 10
PAIRS = (("state_shapley_whittle", "shapley_whittle"), ("shapley_whittle", "linear_whittle"))


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def endpoint(cells, a, b):
    by_seed = {}
    for c in cells:
        by_seed.setdefault(c["seed"], []).append(c["discounted"][a] / c["discounted"]["random"]
                                                 - c["discounted"][b] / c["discounted"]["random"])
    xs = [sum(v) / len(v) for _, v in sorted(by_seed.items())]
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    half = T975_17 * sd / math.sqrt(n)
    out = {"n_seeds": n, "mean": m, "sd": sd, "ci95": [m - half, m + half], "half_width": half,
           "discordant_seeds": sum(abs(x) > 1e-9 for x in xs)}
    lo, hi = out["ci95"]
    if out["discordant_seeds"] < DISCORDANT_FLOOR or half > FLOOR:
        out["verdict"] = "inconclusive"
    elif lo > 0:
        out["verdict"] = "state-conditioned better"
    elif hi < 0:
        out["verdict"] = "state-conditioned worse"
    elif -MARGIN < lo and hi < MARGIN:
        out["verdict"] = "tie"
    else:
        out["verdict"] = "inconclusive"
    return out


def close(x, y, tol=1e-12):
    return abs(x - y) <= tol * max(1.0, abs(x), abs(y))


def check(data, analysis):
    """Return (checks, recomputed). data: reward -> list of cells in file order."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    recomputed = {}
    for r in REWARDS:
        cells = data[r]
        keys = [(c.get("seed"), c.get("init")) for c in cells]
        expected = [(s, i) for s in SEEDS for i in INITS]
        add(f"{r}: membership is the 18 x 5 cohort, no duplicates", sorted(keys) == expected and len(set(keys)) == len(keys),
            f"{len(cells)} cells, {len(set(keys))} unique, expected {len(expected)}")
        add(f"{r}: cells in loop order (seed, init)", keys == expected)
        add(f"{r}: reward field matches file", all(c.get("reward") == r for c in cells))
        add(f"{r}: all 6 policies present", all(set(c["discounted"]) == set(POLICIES) == set(c["normalized"]) for c in cells))
        bad = sum(not close(c["normalized"][p], c["discounted"][p] / c["discounted"]["random"])
                  for c in cells for p in POLICIES)
        add(f"{r}: normalized == discounted / random (paper metric)", bad == 0, f"{bad} of {len(cells) * 6} values off")
        pos = sum(c["discounted"][p] > 0 for c in cells for p in POLICIES)
        add(f"{r}: discounted rewards positive and finite", pos == len(cells) * 6 and all(
            math.isfinite(c["discounted"][p]) for c in cells for p in POLICIES))
        entry = {f"{a}-{b}": endpoint(cells, a, b) for a, b in PAIRS}
        entry["means"] = {p: sum(c["discounted"][p] / c["discounted"]["random"] for c in cells) / len(cells) for p in POLICIES}
        same = [c for c in cells if c["first_divergence"] is None]
        entry["mechanism"] = {"cells_never_diverged": len(same), "cells": len(cells),
                              "nonzero_diff_without_divergence": sum(
                                  abs(c["discounted"]["state_shapley_whittle"] - c["discounted"]["shapley_whittle"]) > 1e-9
                                  for c in same)}
        recomputed[r] = entry
        rep = analysis.get(r, {})
        for k in entry:
            if k in ("means", "mechanism"):
                ok = all((close(entry[k][x], rep.get(k, {}).get(x, float("nan"))) if isinstance(entry[k][x], float)
                          else entry[k][x] == rep.get(k, {}).get(x)) for x in entry[k])
            else:
                got = rep.get(k, {})
                ok = (all(close(entry[k][f], got.get(f, float("nan"))) for f in ("mean", "sd", "half_width"))
                      and all(close(u, v) for u, v in zip(entry[k]["ci95"], got.get("ci95", [None, None]) or [None, None]) if v is not None)
                      and entry[k]["discordant_seeds"] == got.get("discordant_seeds")
                      and entry[k]["verdict"] == got.get("verdict") and entry[k]["n_seeds"] == got.get("n_seeds"))
            add(f"{r}: recomputed {k} matches results/primary-analysis.json", ok)
    lin = data["linear"]
    add("identity: Linear reward gives identical linear, pessimistic and state-conditioned Shapley-Whittle",
        all(c["discounted"]["linear_whittle"] == c["discounted"]["shapley_whittle"] == c["discounted"]["state_shapley_whittle"]
            and c["first_divergence"] is None for c in lin))
    add("identity: Random normalizes to exactly 1", all(c["normalized"]["random"] == 1.0 for r in REWARDS for c in data[r]))
    return checks, recomputed


def load(run_dir):
    return {r: [json.loads(line) for line in open(os.path.join(run_dir, f"{r}.jsonl"))] for r in REWARDS}


def corruptions(data):
    def reorder(d):
        d["subset"][0], d["subset"][1] = d["subset"][1], d["subset"][0]

    def score_change(d):
        d["subset"][3]["discounted"]["state_shapley_whittle"] *= 1.01

    def consistent_score_change(d):
        c = d["subset"][3]
        c["discounted"]["state_shapley_whittle"] *= 1.01
        c["normalized"]["state_shapley_whittle"] = c["discounted"]["state_shapley_whittle"] / c["discounted"]["random"]

    def drop_cell(d):
        d["subset"].pop(10)

    def swap_in_dev_seed(d):
        d["subset"][-1]["seed"] = 900

    def duplicate_cell(d):
        d["subset"][-1] = copy.deepcopy(d["subset"][-2])

    def label_flip(d):
        c = d["subset"][5]
        for key in ("discounted", "normalized"):
            c[key]["state_shapley_whittle"], c[key]["shapley_whittle"] = c[key]["shapley_whittle"], c[key]["state_shapley_whittle"]

    def reward_label_flip(d):
        d["max"][0]["reward"] = "probability"

    def divergence_flip(d):
        d["subset"][0]["first_divergence"] = None

    return [("reorder two cells", reorder), ("score change on one cell", score_change),
            ("score change with normalized edited to match", consistent_score_change),
            ("membership: drop one cell", drop_cell), ("membership: replace a cohort seed with dev seed 900", swap_in_dev_seed),
            ("membership: duplicate a cell", duplicate_cell), ("label flip: swap the two Shapley policies in one cell", label_flip),
            ("label flip: wrong reward name on one cell", reward_label_flip), ("mechanism field flipped to never diverged", divergence_flip)]


def main(run_dir, analysis_path, out_path):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    data = load(run_dir)
    analysis = json.load(open(analysis_path))
    checks, recomputed = check(data, analysis)
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    import gzip
    for r in REWARDS:
        rec = json.loads(gzip.open(os.path.join(run_dir, f"receipt-{r}.json.gz")).read())
        src_hash = [v for k, v in rec.get("input_sha256", {}).items() if k.endswith("src/rmabg.py")]
        checks.append({"name": f"{r}: receipt exit 0 and input src/rmabg.py hash equals sealed hash",
                       "ok": rec.get("returncode") == 0 and not rec.get("timed_out") and src_hash == [freeze["files"]["src/rmabg.py"]],
                       "detail": (src_hash or ["none"])[0][:16]})
    for rel, h in freeze["files"].items():
        checks.append({"name": f"seal: {rel} unchanged since freeze", "ok": sha256(os.path.join(PKG, rel)) == h})
    tests = []
    for name, fn in corruptions(data):
        d = copy.deepcopy(data)
        fn(d)
        try:
            c, _ = check(d, analysis)
            rejected = not all(x["ok"] for x in c)
        except (KeyError, ZeroDivisionError, TypeError, ValueError):
            rejected = True
        tests.append({"name": name, "rejected": rejected})
    inputs = {os.path.relpath(os.path.join(run_dir, f"{r}.jsonl"), PKG): sha256(os.path.join(run_dir, f"{r}.jsonl")) for r in REWARDS}
    inputs[os.path.relpath(analysis_path, PKG)] = sha256(analysis_path)
    prim = recomputed["subset"]["state_shapley_whittle-shapley_whittle"]
    out = {"validator": "validate/validate_primary.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": prim["mean"], "primary_ci95": prim["ci95"],
                          "primary_half_width": prim["half_width"], "primary_verdict": prim["verdict"],
                          "per_reward": recomputed},
           "notes": ["t(17, 0.975) = 2.110 taken from PROTOCOL.md, not recomputed.",
                     "The mechanism counts are recomputed as defined; they do not test whether first_divergence itself is computed correctly (see AMENDMENT-1.md)."]}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print("passed" if out["passed"] else "FAILED", sum(c["ok"] for c in checks), "of", len(checks), "checks;",
          sum(t["rejected"] for t in tests), "of", len(tests), "corruptions rejected; primary", prim["mean"], prim["ci95"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
