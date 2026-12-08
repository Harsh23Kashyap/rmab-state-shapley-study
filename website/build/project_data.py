"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
REWARDS = ["subset", "max", "probability", "linear"]
POLICIES = ["random", "vanilla", "greedy", "linear_whittle", "shapley_whittle", "state_shapley_whittle"]
DIGITS = 4


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cells(reward):
    out = []
    for line in open(os.path.join(PKG, "results", "primary", f"{reward}.jsonl")):
        row = json.loads(line)
        assert row["reward"] == reward
        out.append({
            "seed": row["seed"],
            "init": row["init"],
            "normalized": {p: round(row["normalized"][p], DIGITS) for p in POLICIES},
            "first_divergence": row["first_divergence"],
        })
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["digits"] = DIGITS
    data["policies"] = POLICIES
    data["cells"] = {r: cells(r) for r in REWARDS}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
