"""Independent validator for results/run-1 (written from PROTOCOL.md and the raw files; imports no producer code).

Recomputes from the raw data: the document split, per-document gold mention counts and their seen or unseen
bucket (gold (string, type) pairs of eng.train), so a reorder, a membership change or a flipped bucket label
in per_document.json is caught. Recomputes from per_document.json: every count, F1, recall, D_within, dF1,
the mix part, and a fresh document bootstrap of D_within and of the mechanism-check gap.
"""
import copy
import hashlib
import json
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache/datasets/acl2023_conllpp-d9ddf55/dataset")
FILES = {"conll2003": os.path.join(DATA, "non_tabular_conll/eng.testb"),
         "conllpp": os.path.join(DATA, "conllpp.txt"),
         "train": os.path.join(DATA, "non_tabular_conll/eng.train")}
# PROTOCOL.md "Data" gives the first 8 and last 4 hex digits of each test-file hash.
PROTOCOL_HASH = {"conll2003": ("b032c49f", "6dcb"), "conllpp": ("bd08b7a4", "353b")}
EXPECTED_DOCS = {"conll2003": (160, 120), "conllpp": (131, 98)}
RUN = "results/run-1"
MECH = "results/amendment-1-mechanism/mechanism-check.json"
OUT = "results/extension-validation.json"
TOL = 1e-9
BOOT_TOL = 0.5


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def read_docs(path):
    docs, sent = [], []
    for line in open(path, encoding="utf-8"):
        parts = line.split()
        if not parts:
            if sent:
                docs[-1].append(sent)
                sent = []
            continue
        if parts[0] == "-DOCSTART-":
            if sent:
                docs[-1].append(sent)
                sent = []
            docs.append([])
            continue
        sent.append((parts[0], parts[-1]))
    if sent:
        docs[-1].append(sent)
    return docs


def chunks(tags):
    """conlleval chunk rules; IOB1 and IOB2 give the same chunks."""
    out, start, typ = [], None, None
    for i, t in enumerate(tags + ["O"]):
        pre, _, k = t.partition("-")
        begins = pre == "B" or (pre == "I" and (typ is None or k != typ))
        if start is not None and (pre == "O" or begins):
            out.append((start, i, typ))
            start, typ = None, None
        if begins:
            start, typ = i, k
    return out


def gold_mentions(sent):
    words = [w for w, _ in sent]
    return [(" ".join(words[s:e]), k) for s, e, k in chunks([t for _, t in sent])]


def expected_gold(docs, seen):
    rows = []
    for doc in docs:
        m = [x for sent in doc for x in gold_mentions(sent)]
        s = sum(1 for x in m if x in seen)
        rows.append({"n_gold": len(m), "gold_seen": s, "gold_unseen": len(m) - s})
    return rows


def tot(rows):
    keys = ("tp", "n_pred", "n_gold", "gold_seen", "hit_seen", "gold_unseen", "hit_unseen")
    return {k: sum(r[k] for r in rows) for k in keys}


def f1(t):
    return 200.0 * t["tp"] / (t["n_pred"] + t["n_gold"])


def within(old, new):
    u = new["gold_unseen"] / new["n_gold"]
    rw = (1 - u) * old["hit_seen"] / old["gold_seen"] + u * old["hit_unseen"] / old["gold_unseen"]
    return 100 * (rw - (new["hit_seen"] + new["hit_unseen"]) / new["n_gold"])


def pct(v):
    v = sorted(v)
    return [v[int(0.025 * (len(v) - 1))], v[int(0.975 * (len(v) - 1))]]


def validate(per_doc, summary, mech, gold, checks):
    def chk(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    totals = {}
    for name in ("conll2003", "conllpp"):
        rows = per_doc[name]
        chk(f"{name} cohort size", len(rows) == EXPECTED_DOCS[name][1] == summary[name]["documents"],
            f"{len(rows)} rows, expected {EXPECTED_DOCS[name][1]}")
        exp = gold[name]
        bad = [i for i, (r, e) in enumerate(zip(rows, exp)) if any(r[k] != e[k] for k in e)]
        chk(f"{name} per-document gold counts and buckets match raw data in order",
            len(rows) == len(exp) and not bad, f"mismatched rows {bad[:5]} of {len(exp)}")
        ident = [i for i, r in enumerate(rows) if r["gold_seen"] + r["gold_unseen"] != r["n_gold"]
                 or r["hit_seen"] + r["hit_unseen"] != r["tp"] or r["hit_seen"] > r["gold_seen"]
                 or r["hit_unseen"] > r["gold_unseen"] or r["tp"] > min(r["n_pred"], r["n_gold"])]
        chk(f"{name} per-document identities", not ident,
            "gold_seen+gold_unseen=n_gold, hit_seen+hit_unseen=tp, hits<=gold, tp<=min(pred,gold); bad " + str(ident[:5]))
        t = tot(rows)
        totals[name] = t
        s = summary[name]
        chk(f"{name} summary counts equal per-document sums", s["counts"] == t, json.dumps(t))
        rec = {"f1": f1(t), "recall": t["tp"] / t["n_gold"], "recall_seen": t["hit_seen"] / t["gold_seen"],
               "recall_unseen": t["hit_unseen"] / t["gold_unseen"], "unseen_share": t["gold_unseen"] / t["n_gold"]}
        off = {k: (s[k], v) for k, v in rec.items() if abs(s[k] - v) > TOL}
        chk(f"{name} F1, recall, bucket recalls, unseen share", not off, json.dumps(off) if off else "all within 1e-9")
        floor = t["gold_unseen"] >= 300
        chk(f"{name} unseen-mention floor (>= 300)", floor, str(t["gold_unseen"]))
    old, new = totals["conll2003"], totals["conllpp"]
    d = within(old, new)
    drop = 100 * (old["tp"] / old["n_gold"] - new["tp"] / new["n_gold"])
    df1 = (f1(new) - f1(old)) / f1(old) * 100
    for key, val in (("within_drop_points", d), ("recall_drop_points", drop), ("mix_part_points", drop - d),
                     ("delta_f1", df1), ("mix_share", (drop - d) / drop)):
        chk(f"summary {key}", abs(summary[key] - val) <= TOL, f"reported {summary[key]}, recomputed {val}")
    rng = random.Random(12345)
    a, b = per_doc["conll2003"], per_doc["conllpp"]
    draws_d, draws_gap = [], []
    for _ in range(2000):
        ta, tb = tot(rng.choices(a, k=len(a))), tot(rng.choices(b, k=len(b)))
        draws_d.append(within(ta, tb))
        draws_gap.append(100 * (ta["hit_seen"] / ta["gold_seen"] - ta["hit_unseen"] / ta["gold_unseen"]))
    ci = pct(draws_d)
    rep = summary["bootstrap"]["within_drop"]["ci95"]
    chk("D_within bootstrap interval reproduced by an independent bootstrap (seed 12345)",
        all(abs(x - y) <= BOOT_TOL for x, y in zip(ci, rep)), f"independent {ci}, reported {rep}, tolerance {BOOT_TOL}")
    chk("decision rule: H_drift (lower bound above 1.0) under both intervals", ci[0] > 1.0 and rep[0] > 1.0,
        f"lower bounds {ci[0]:.3f} and {rep[0]:.3f}")
    gap = 100 * (old["hit_seen"] / old["gold_seen"] - old["hit_unseen"] / old["gold_unseen"])
    gci = pct(draws_gap)
    chk("mechanism check point value", abs(mech["seen_minus_unseen_recall_points"] - gap) <= TOL
        and mech["documents"] == len(a), f"reported {mech['seen_minus_unseen_recall_points']}, recomputed {gap}")
    chk("mechanism check interval and pass", mech["passed"] == (gci[0] > 0) and gci[0] > 0
        and all(abs(x - y) <= BOOT_TOL for x, y in zip(gci, mech["ci95"])), f"independent {gci}, reported {mech['ci95']}")
    chk("ordering check dF1 < 0", df1 < 0, f"{df1:.3f}")
    return {"primary_endpoint": d, "primary_ci95_independent_bootstrap": ci, "recall_drop_points": drop,
            "mix_part_points": drop - d, "delta_f1": df1, "f1_conll2003": f1(old), "f1_conllpp": f1(new),
            "mechanism_gap_points": gap, "mechanism_ci95_independent_bootstrap": gci, "counts": totals}


def corruptions(per_doc, summary):
    out = []

    def reorder(p, s):
        p["conll2003"][0], p["conll2003"][1] = p["conll2003"][1], p["conll2003"][0]
    out.append(("reorder: swap the first two CoNLL-2003 document rows", reorder))

    def score_change(p, s):
        p["conllpp"][5]["tp"] -= 1
        p["conllpp"][5]["hit_unseen"] -= 1
    out.append(("score change: one fewer true positive in one CoNLL++ document", score_change))

    def summary_change(p, s):
        s["within_drop_points"] += 0.5
    out.append(("score change: D_within in summary.json raised by 0.5", summary_change))

    def membership(p, s):
        p["conllpp"][7] = dict(p["conllpp"][8])
    out.append(("membership change: one CoNLL++ document replaced by a copy of another", membership))

    def drop_doc(p, s):
        p["conll2003"].pop()
    out.append(("membership change: last CoNLL-2003 document removed", drop_doc))

    def label_flip(p, s):
        r = next(r for r in p["conll2003"] if r["gold_unseen"] > 0 and r["hit_unseen"] > 0)
        r["gold_unseen"] -= 1
        r["hit_unseen"] -= 1
        r["gold_seen"] += 1
        r["hit_seen"] += 1
    out.append(("label flip: one hit mention moved from unseen to seen", label_flip))
    return out


def main():
    checks = []
    hashes = {k: sha256(v) for k, v in FILES.items()}
    for k, (head, tail) in PROTOCOL_HASH.items():
        checks.append({"name": f"{k} input hash matches PROTOCOL.md", "ok": hashes[k].startswith(head)
                       and hashes[k].endswith(tail), "detail": hashes[k]})
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))["files"]
    changed = [p for p, d in seal.items() if sha256(os.path.join(PKG, p)) != d]
    checks.append({"name": "sealed files unchanged", "ok": not changed, "detail": f"{len(seal) - len(changed)} of {len(seal)} match"})
    seen = set()
    for doc in read_docs(FILES["train"]):
        for sent in doc:
            seen.update(gold_mentions(sent))
    gold = {}
    for name in ("conll2003", "conllpp"):
        docs = read_docs(FILES[name])
        checks.append({"name": f"{name} document count in raw file", "ok": len(docs) == EXPECTED_DOCS[name][0],
                       "detail": f"{len(docs)}"})
        gold[name] = expected_gold([d for i, d in enumerate(docs) if i % 4 != 0], seen)
    pd_path, s_path = os.path.join(PKG, RUN, "per_document.json"), os.path.join(PKG, RUN, "summary.json")
    per_doc, summary = json.load(open(pd_path)), json.load(open(s_path))
    mech = json.load(open(os.path.join(PKG, MECH)))
    recomputed = validate(per_doc, summary, mech, gold, checks)
    tests = []
    for name, fn in corruptions(per_doc, summary):
        p, s, c = copy.deepcopy(per_doc), copy.deepcopy(summary), []
        fn(p, s)
        try:
            validate(p, s, mech, gold, c)
            rejected = not all(x["ok"] for x in c)
        except (KeyError, IndexError, ZeroDivisionError, StopIteration):
            rejected = True
        tests.append({"name": name, "rejected": rejected, "failed_checks": [x["name"] for x in c if not x["ok"]]})
    passed = all(x["ok"] for x in checks) and all(t["rejected"] for t in tests)
    rec = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": {f"{RUN}/per_document.json": sha256(pd_path), f"{RUN}/summary.json": sha256(s_path),
                      MECH: sha256(os.path.join(PKG, MECH)),
                      "cache/datasets/acl2023_conllpp-d9ddf55/dataset/non_tabular_conll/eng.testb": hashes["conll2003"],
                      "cache/datasets/acl2023_conllpp-d9ddf55/dataset/conllpp.txt": hashes["conllpp"],
                      "cache/datasets/acl2023_conllpp-d9ddf55/dataset/non_tabular_conll/eng.train": hashes["train"]},
           "passed": passed, "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
           "not_checked": ["true positives and predicted counts against the tagger (needs model inference; the clean "
                           "rerun covers them)", "the bootstrap draws themselves (seeded RNG of the producer is not "
                           "reproduced; an independent bootstrap is compared with tolerance 0.5 points)"]}
    if "--dry-run" not in sys.argv:
        with open(os.path.join(PKG, OUT), "x") as f:
            json.dump(rec, f, indent=1)
    print("passed", passed, f"{sum(x['ok'] for x in checks)} of {len(checks)} checks,",
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected, D_within {recomputed['primary_endpoint']:.4f}")
    for x in checks:
        if not x["ok"]:
            print("FAIL", x)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
