"""Check a case card exported from the site against the bundled data.json.

Usage: python3 website/tools/check_export.py <case-card.json> [data.json]
Exit 0 only if the card's provenance, claim ids, cell values and comparison all match the data it names.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(HERE, "..", "dist", "data.json")


def main():
    if len(sys.argv) < 2:
        print("usage: check_export.py <case-card.json> [data.json]")
        return 2
    card = json.load(open(sys.argv[1]))
    data = json.load(open(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_DATA))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if card.get("schema") != 1 or card.get("kind") != "case-card":
        problems.append("not a case card")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the bundled data")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    rows = data["cells"].get(card.get("reward"), [])
    cell = next((r for r in rows if r["seed"] == card.get("seed") and r["init"] == card.get("init")), None)
    if cell is None:
        problems.append("no such cell")
    else:
        if card.get("normalized") != cell["normalized"]:
            problems.append("normalized scores differ from the cell")
        if card.get("first_divergence") != cell["first_divergence"]:
            problems.append("first_divergence differs from the cell")
        cmp = card.get("compare", {})
        a, b = cmp.get("a"), cmp.get("b")
        if a not in cell["normalized"] or b not in cell["normalized"]:
            problems.append("compare names an unknown policy")
        elif not isinstance(cmp.get("difference"), (int, float)) or abs(cell["normalized"][a] - cell["normalized"][b] - cmp["difference"]) > 0.5 * 10 ** -data["digits"] + 1e-12:
            problems.append("compare difference is wrong")
    for p in problems:
        print("FAIL", p)
    print("case card", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
