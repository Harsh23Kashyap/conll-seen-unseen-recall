"""Discriminating-power check on the development slice counts (no new model calls)."""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import conll_eval as ce  # noqa: E402

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
per_doc = json.load(open(os.path.join(PKG, "results/baseline-dev/per_document.json")))
old_docs, new_docs = per_doc["conll2003"], per_doc["conllpp"]


def within(o, w):
    u = w["gold_unseen"] / w["n_gold"]
    rew = (1 - u) * ce.recall(o, "seen") + u * ce.recall(o, "unseen")
    return 100 * (rew - ce.recall(w))


rng = random.Random(0)
draws = []
for _ in range(2000):
    o = ce.totals(rng.choices(old_docs, k=len(old_docs)))
    w = ce.totals(rng.choices(new_docs, k=len(new_docs)))
    draws.append(within(o, w))
mean = sum(draws) / len(draws)
sd = math.sqrt(sum((x - mean) ** 2 for x in draws) / len(draws))
point = within(ce.totals(old_docs), ce.totals(new_docs))
dev_docs, eval_docs = len(old_docs) + len(new_docs), (160 - 40) + (131 - 33)
sd_eval = sd * math.sqrt(dev_docs / eval_docs)
out = {
    "within_bucket_drop_points_dev": point, "bootstrap_sd_dev": sd, "dev_documents": dev_docs,
    "eval_documents": eval_docs, "projected_sd_eval": sd_eval, "projected_halfwidth_eval": 1.96 * sd_eval,
    "mde_points_80pct_vs_threshold_1": 1.0 + (1.96 + 0.84) * sd_eval,
    "min_documents_for_halfwidth_2": math.ceil(dev_docs * (1.96 * sd / 2.0) ** 2),
}
print(json.dumps(out, indent=1))
