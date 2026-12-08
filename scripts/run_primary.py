"""Primary run on the sealed evaluation cohort. Refuses to start if the seal is broken or the output exists.

Usage: python scripts/run_primary.py <out_dir>
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import numpy as np  # noqa: E402
import rmabg  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_SEEDS = tuple(range(1000, 1018))
INITS = range(5)
REPLICATES = 4


def worker(reward, out_path):
    with integrity.open_new(out_path) as f:
        for seed in EVAL_SEEDS:
            for init in INITS:
                cell = rmabg.run_cell(seed, init, reward, replicates=REPLICATES)
                inst = rmabg.make_instance(seed, 10, reward)
                init_state = np.random.default_rng([seed, init, 7]).integers(0, 2, 10)
                uniforms = np.random.default_rng([seed, init, 0, 13]).uniform(size=(50, 10))
                cell["first_divergence"] = rmabg.first_divergence(
                    inst, "shapley_whittle", "state_shapley_whittle", 5, init_state, uniforms)
                f.write(json.dumps(cell) + "\n")
                f.flush()


def main(out_dir):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    os.makedirs(out_dir, exist_ok=False)
    for reward in rmabg.REWARDS:
        out = os.path.join(out_dir, f"{reward}.jsonl")
        receipt = integrity.run_with_receipt(
            [sys.executable, os.path.abspath(__file__), "--worker", reward, out],
            os.path.join(out_dir, f"receipt-{reward}.json.gz"), cwd=PKG, timeout=3600,
            inputs=[os.path.join(PKG, "src", "rmabg.py")])
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                                  {"reward": reward, "returncode": receipt["returncode"], "seconds": receipt["seconds"]})


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(sys.argv[2], sys.argv[3])
    else:
        main(sys.argv[1])
