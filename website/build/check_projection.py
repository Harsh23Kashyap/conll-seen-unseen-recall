"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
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
    summary = json.load(open(os.path.join(PKG, "results", "run-1", "summary.json")))
    per_doc = json.load(open(os.path.join(PKG, "results", "run-1", "per_document.json")))
    for name in ("conll2003", "conllpp"):
        s = data["sets"][name]
        if s["documents"] != summary[name]["documents"]:
            problems.append(f"{name} documents differ")
        for k, v in s["counts"].items():
            if summary[name]["counts"][k] != v:
                problems.append(f"{name} count {k} differs")
        rows = data["per_document"][name]
        if len(rows) != len(per_doc[name]) or len(rows) != s["documents"]:
            problems.append(f"{name} per-document length differs")
        for i, (a, b) in enumerate(zip(rows, per_doc[name])):
            if any(a[k] != b[k] for k in a):
                problems.append(f"{name} document {i} differs")
        if sum(r["n_gold"] for r in rows) != s["counts"]["n_gold"]:
            problems.append(f"{name} per-document gold does not sum to the set total")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
