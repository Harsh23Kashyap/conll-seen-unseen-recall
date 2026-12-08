"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
# Validation inputs under cache/ live in the shared download cache two levels above the package.
SHARED = os.path.abspath(os.path.join(PKG, "..", ".."))


def resolve(rel):
    return os.path.join(SHARED if rel.startswith("cache/") else PKG, rel)
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    summary = json.load(open(os.path.join(PKG, "results", "run-1", "summary.json")))
    per_doc = json.load(open(os.path.join(PKG, "results", "run-1", "per_document.json")))
    keys = ("gold_seen", "gold_unseen", "hit_seen", "hit_unseen", "n_gold")
    data["sets"] = {name: {"documents": summary[name]["documents"], "counts": {k: summary[name]["counts"][k] for k in keys}} for name in ("conll2003", "conllpp")}
    data["per_document"] = {name: [{k: d[k] for k in keys} for d in per_doc[name]] for name in ("conll2003", "conllpp")}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
