"""Summarise the development slice: per-policy means and the paired differences used for the power check."""
import json
import math
import sys
from collections import defaultdict

cells = [json.loads(line) for line in open(sys.argv[1])]
by = defaultdict(list)
for c in cells:
    by[c["reward"]].append(c)
out = {}
for reward, cs in by.items():
    pols = cs[0]["normalized"].keys()
    means = {p: round(sum(c["normalized"][p] for c in cs) / len(cs), 4) for p in pols}
    diffs = {}
    for a, b in (("state_shapley_whittle", "shapley_whittle"), ("shapley_whittle", "linear_whittle")):
        seed_means = defaultdict(list)
        for c in cs:
            seed_means[c["seed"]].append(c["normalized"][a] - c["normalized"][b])
        cell_d = [x for v in seed_means.values() for x in v]
        m = sum(cell_d) / len(cell_d)
        sd = math.sqrt(sum((x - m) ** 2 for x in cell_d) / (len(cell_d) - 1))
        sm = [sum(v) / len(v) for v in seed_means.values()]
        smm = sum(sm) / len(sm)
        ssd = math.sqrt(sum((x - smm) ** 2 for x in sm) / (len(sm) - 1))
        diffs[f"{a}-{b}"] = {"mean": round(m, 4), "cell_sd": round(sd, 4), "seed_sd": round(ssd, 4),
                             "nonzero_cells": sum(abs(x) > 1e-9 for x in cell_d), "cells": len(cell_d)}
    out[reward] = {"n_cells": len(cs), "means": means, "paired": diffs}
print(json.dumps(out, indent=1))
