"""Check a downloaded case record against the bundled data.json: provenance, claim ids and every count."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ("gold_seen", "gold_unseen", "hit_seen", "hit_unseen", "n_gold")


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json next to the site")


def check(record, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own sha256")
    if record.get("data_sha256") != data["data_sha256"]:
        problems.append("record data_sha256 differs from the bundled data")
    if record.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not record.get("claim_ids") or any(c not in known for c in record["claim_ids"]):
        problems.append("claim_ids missing or unknown")
    for part in ("case", "compare"):
        item = record.get(part)
        if not isinstance(item, dict) or item.get("set") not in data["sets"]:
            problems.append(f"{part}: unknown set")
            continue
        pos = item.get("position")
        if pos is None:
            expected = data["sets"][item["set"]]["counts"]
        elif isinstance(pos, int) and 0 <= pos < len(data["per_document"][item["set"]]):
            expected = data["per_document"][item["set"]][pos]
        else:
            problems.append(f"{part}: position out of range")
            continue
        counts = item.get("counts", {})
        for k in KEYS:
            if counts.get(k) != expected[k]:
                problems.append(f"{part}: {k} is {counts.get(k)}, data has {expected[k]}")
        if counts.get("gold_seen", 0) + counts.get("gold_unseen", 0) != counts.get("n_gold"):
            problems.append(f"{part}: seen plus unseen does not equal gold")
    if record.get("case", {}).get("position") is None:
        problems.append("case must be one document")
    return problems


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: check_export.py <case-record.json>")
    problems = check(json.load(open(sys.argv[1])), load_data())
    for p in problems:
        print("FAIL", p)
    print("case record", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
