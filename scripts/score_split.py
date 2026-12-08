"""Tag one split of both test sets and write per-document counts and a summary. Refuses to overwrite."""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import conll_eval as ce  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["dev", "eval"])
    ap.add_argument("outdir")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    for name, digest in ce.EXPECTED_SHA256.items():
        if ce.sha256(ce.FILES[name]) != digest:
            sys.exit(f"input hash mismatch: {name}")
    forms = ce.train_surface_forms()
    tok, model = ce.load_tagger()
    summary, per_doc = {"part": args.part}, {}
    for name in ("conll2003", "conllpp"):
        start = time.time()
        docs = ce.split_docs(ce.read_conll(ce.FILES[name]), args.part)
        counts = []
        for doc in docs:
            preds = ce.tag_sentences([w for w, _ in doc], tok, model)
            counts.append(ce.score_document(doc, preds, forms))
        per_doc[name] = counts
        t = ce.totals(counts)
        summary[name] = {"documents": len(docs), "counts": t, "f1": ce.f1(t), "recall": ce.recall(t),
                         "recall_seen": ce.recall(t, "seen"), "recall_unseen": ce.recall(t, "unseen"),
                         "unseen_share": t["gold_unseen"] / t["n_gold"], "seconds": round(time.time() - start, 1)}
        print(name, summary[name], flush=True)
    old, new = ce.totals(per_doc["conll2003"]), ce.totals(per_doc["conllpp"])
    boot = ce.bootstrap(per_doc["conll2003"], per_doc["conllpp"])
    summary["delta_f1"] = ce.delta_f1(old, new)
    summary["recall_drop_points"] = 100 * (ce.recall(old) - ce.recall(new))
    summary["mix_share"] = ce.mix_share(old, new)
    summary["within_drop_points"] = ce.within_drop(old, new)
    summary["mix_part_points"] = summary["recall_drop_points"] - summary["within_drop_points"]
    summary["bootstrap"] = {k: {"ci95": ce.interval(v), "sd": (sum((x - sum(v) / len(v)) ** 2 for x in v if x == x) / len(v)) ** 0.5}
                            for k, v in boot.items()}
    with open(os.path.join(args.outdir, "per_document.json"), "x") as f:
        f.write(ce.dump(per_doc))
    with open(os.path.join(args.outdir, "summary.json"), "x") as f:
        f.write(ce.dump(summary))
    print(ce.dump(summary))


if __name__ == "__main__":
    main()
