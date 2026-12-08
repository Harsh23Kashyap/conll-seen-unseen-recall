"""AMENDMENT-1: mechanism check from run-1 per-document counts (R_2003,seen minus R_2003,unseen, document bootstrap)."""
import json
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import conll_eval as ce  # noqa: E402


def gap(t):
    return 100 * (ce.recall(t, "seen") - ce.recall(t, "unseen"))


def main(run="run-1", out_name="amendment-1-mechanism"):
    docs = json.load(open(os.path.join(PKG, "results", run, "per_document.json")))["conll2003"]
    out_dir = os.path.join(PKG, "results", out_name)
    os.makedirs(out_dir)
    rng = random.Random(0)
    draws = [gap(ce.totals(rng.choices(docs, k=len(docs)))) for _ in range(2000)]
    point = gap(ce.totals(docs))
    ci = ce.interval(draws)
    res = {"source": f"results/{run}/per_document.json", "documents": len(docs),
           "seen_minus_unseen_recall_points": point, "ci95": ci, "resamples": 2000, "seed": 0,
           "passed": point > 0 and ci[0] > 0}
    with open(os.path.join(out_dir, "mechanism-check.json"), "x") as f:
        f.write(ce.dump(res))
    print(ce.dump(res))


if __name__ == "__main__":
    main()
