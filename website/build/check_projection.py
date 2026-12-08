"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    digits = data["digits"]
    for reward, rows in data["cells"].items():
        src = [json.loads(line) for line in open(os.path.join(PKG, "results", "primary", f"{reward}.jsonl"))]
        if len(src) != len(rows):
            problems.append(f"{reward}: {len(rows)} cells, source has {len(src)}")
            continue
        for got, want in zip(rows, src):
            if (got["seed"], got["init"], got["first_divergence"]) != (want["seed"], want["init"], want["first_divergence"]):
                problems.append(f"{reward} seed {want['seed']} init {want['init']}: key or divergence differs")
            for p in data["policies"]:
                if got["normalized"][p] != round(want["normalized"][p], digits):
                    problems.append(f"{reward} seed {want['seed']} init {want['init']} {p} differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
