"""Pre-registered analysis of the primary run. Usage: python scripts/analyze.py <run_dir>"""
import json
import math
import os
import sys
from collections import defaultdict

T975 = {17: 2.110}
MARGIN = 0.01
FLOOR = 0.005
DISCORDANT_FLOOR = 10


def seed_level(cells, a, b):
    per = defaultdict(list)
    for c in cells:
        per[c["seed"]].append(c["normalized"][a] - c["normalized"][b])
    return [sum(v) / len(v) for v in per.values()]


def summary(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    half = T975[n - 1] * sd / math.sqrt(n)
    return {"n_seeds": n, "mean": m, "sd": sd, "ci95": [m - half, m + half], "half_width": half,
            "discordant_seeds": sum(abs(x) > 1e-9 for x in xs)}


def verdict(s):
    if s["discordant_seeds"] < DISCORDANT_FLOOR or s["half_width"] > FLOOR:
        return "inconclusive"
    lo, hi = s["ci95"]
    if lo > 0:
        return "state-conditioned better"
    if hi < 0:
        return "state-conditioned worse"
    if -MARGIN < lo and hi < MARGIN:
        return "tie"
    return "inconclusive"


def main(run_dir):
    report = {}
    for name in sorted(os.listdir(run_dir)):
        if not name.endswith(".jsonl") or name == "progress.jsonl":
            continue
        reward = name[:-6]
        cells = [json.loads(line) for line in open(os.path.join(run_dir, name))]
        entry = {}
        for a, b in (("state_shapley_whittle", "shapley_whittle"), ("shapley_whittle", "linear_whittle")):
            s = summary(seed_level(cells, a, b))
            s["verdict"] = verdict(s)
            entry[f"{a}-{b}"] = s
        entry["means"] = {p: sum(c["normalized"][p] for c in cells) / len(cells) for p in cells[0]["normalized"]}
        same = [c for c in cells if c["first_divergence"] is None]
        entry["mechanism"] = {"cells_never_diverged": len(same), "cells": len(cells),
                              "nonzero_diff_without_divergence": sum(
                                  abs(c["discounted"]["state_shapley_whittle"] - c["discounted"]["shapley_whittle"]) > 1e-9
                                  for c in same)}
        report[reward] = entry
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
