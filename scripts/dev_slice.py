"""Development-slice run (before the seal): baseline ordering and the discriminating-power numbers.

Usage: python scripts/dev_slice.py <out_dir>
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import rmabg  # noqa: E402

DEV_SEEDS = (900, 901, 902)
INITS = range(5)


def main(out_dir):
    os.makedirs(out_dir, exist_ok=False)
    started = time.time()
    with open(os.path.join(out_dir, "cells.jsonl"), "x") as f:
        for reward in rmabg.REWARDS:
            for seed in DEV_SEEDS:
                for init in INITS:
                    cell = rmabg.run_cell(seed, init, reward, replicates=4)
                    f.write(json.dumps(cell) + "\n")
                    f.flush()
    with open(os.path.join(out_dir, "timing.json"), "x") as f:
        json.dump({"seconds": round(time.time() - started, 1)}, f)


if __name__ == "__main__":
    main(sys.argv[1])
