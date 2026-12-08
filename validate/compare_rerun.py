"""Compare a clean rerun with the primary run by the PROTOCOL.md rerun rule (stdlib only).

Rule: every per-cell discounted reward within 1e-9 relative. Also checked exactly: cell keys and
order, first_divergence. Normalized values are compared at the same tolerance. Timings excluded.

Usage: python3 validate/compare_rerun.py <primary_dir> <rerun_dir> <out_json> <command> [started finished]
"""
import json
import os
import sys

REWARDS = ("linear", "max", "probability", "subset")
TOL = 1e-9


def rel(a, b):
    return abs(a - b) / max(abs(a), abs(b), 1e-300)


def main(primary, rerun, out_path, command, started="", finished=""):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    diffs, n_values, worst = [], 0, 0.0
    for r in REWARDS:
        a = [json.loads(x) for x in open(os.path.join(primary, f"{r}.jsonl"))]
        b = [json.loads(x) for x in open(os.path.join(rerun, f"{r}.jsonl"))]
        if [(c["seed"], c["init"]) for c in a] != [(c["seed"], c["init"]) for c in b]:
            diffs.append({"reward": r, "field": "cell keys or order"})
            continue
        for ca, cb in zip(a, b):
            for key in ("discounted", "normalized"):
                if set(ca[key]) != set(cb[key]):
                    diffs.append({"reward": r, "seed": ca["seed"], "init": ca["init"], "field": f"{key} policy set"})
                    continue
                for p in ca[key]:
                    n_values += 1
                    d = rel(ca[key][p], cb[key][p])
                    worst = max(worst, d)
                    if d > TOL:
                        diffs.append({"reward": r, "seed": ca["seed"], "init": ca["init"], "field": f"{key}.{p}",
                                      "primary": ca[key][p], "rerun": cb[key][p], "rel_diff": d})
            if ca["first_divergence"] != cb["first_divergence"]:
                diffs.append({"reward": r, "seed": ca["seed"], "init": ca["init"], "field": "first_divergence",
                              "primary": ca["first_divergence"], "rerun": cb["first_divergence"]})
    out = {"label": "clean rerun",
           "environment": "same locked venv (environment/.venv from uv.lock, no rebuild); PYTHONDONTWRITEBYTECODE=1, python -B, "
                          "PYTHONPYCACHEPREFIX set to an empty directory so no existing bytecode is read; fresh output directory",
           "commands": [command], "started": started, "finished": finished,
           "compared": [f"results/rerun-1/{r}.jsonl[*].{f}" for r in REWARDS for f in ("seed", "init", "discounted.*", "normalized.*", "first_divergence")],
           "excluded_fields": ["timings (progress.jsonl seconds, receipt seconds)", "receipt cmd paths"],
           "tolerances": {"discounted.*": "1e-9 relative (PROTOCOL.md Rerun tolerance)", "normalized.*": "1e-9 relative",
                          "seed, init, order, first_divergence": "exact"},
           "values_compared": n_values, "max_rel_diff": worst,
           "matched": not diffs, "differences": diffs[:50], "n_differences": len(diffs)}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print("matched" if out["matched"] else "NOT matched", n_values, "values, max rel diff", worst, "differences", len(diffs))


if __name__ == "__main__":
    main(*sys.argv[1:])
