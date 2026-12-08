import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import conll_eval as ce  # noqa: E402
from seqeval.metrics import f1_score  # noqa: E402


def test_iob1_to_iob2():
    assert ce.iob1_to_iob2(["I-PER", "I-PER", "O", "I-LOC", "B-LOC"]) == ["B-PER", "I-PER", "O", "B-LOC", "B-LOC"]


def test_spans_match_seqeval_counts():
    gold = [["B-PER", "I-PER", "O", "B-LOC"], ["I-ORG", "I-ORG", "B-MISC"]]
    pred = [["B-PER", "I-PER", "O", "B-ORG"], ["B-ORG", "I-ORG", "O"]]
    t = {"tp": 0, "n_pred": 0, "n_gold": 0}
    for g, p in zip(gold, pred):
        gs, ps = set(ce.spans(g)), set(ce.spans(p))
        t["tp"] += len(gs & ps)
        t["n_pred"] += len(ps)
        t["n_gold"] += len(gs)
    assert abs(ce.f1(t) / 100 - f1_score([ce.iob1_to_iob2(g) for g in gold], pred)) < 1e-9


def test_split_is_disjoint_and_complete():
    docs = list(range(131))
    dev, ev = ce.split_docs(docs, "dev"), ce.split_docs(docs, "eval")
    assert len(dev) == 33 and len(ev) == 98 and not set(dev) & set(ev)


def test_mix_share_full_mix_effect():
    old = {"tp": 80, "n_gold": 100, "gold_seen": 50, "hit_seen": 50, "gold_unseen": 50, "hit_unseen": 30}
    new = {"tp": 60, "n_gold": 100, "gold_seen": 0, "hit_seen": 0, "gold_unseen": 100, "hit_unseen": 60}
    assert abs(ce.mix_share(old, new) - 1.0) < 1e-9


def test_read_conll_documents(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("-DOCSTART- -X- -X- O\n\nA x x I-PER\nB x x O\n\nC x x I-LOC\n\n-DOCSTART- -X- -X- O\n\nD x x O\n")
    docs = ce.read_conll(str(p))
    assert len(docs) == 2 and docs[0][1] == (["C"], ["I-LOC"])


def test_score_document_buckets():
    forms = {("A", "PER")}
    c = ce.score_document([(["A", "x", "B"], ["B-PER", "O", "B-LOC"])], [["B-PER", "O", "O"]], forms)
    assert (c["gold_seen"], c["hit_seen"], c["gold_unseen"], c["hit_unseen"]) == (1, 1, 1, 0)


def test_within_drop_zero_when_mix_explains_all():
    old = {"tp": 80, "n_gold": 100, "gold_seen": 50, "hit_seen": 50, "gold_unseen": 50, "hit_unseen": 30}
    new = {"tp": 60, "n_gold": 100, "gold_seen": 0, "hit_seen": 0, "gold_unseen": 100, "hit_unseen": 60}
    assert abs(ce.within_drop(old, new)) < 1e-9


def test_within_drop_matches_dev_power_check():
    import json
    pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    per_doc = json.load(open(os.path.join(pkg, "results/baseline-dev/per_document.json")))
    d = ce.within_drop(ce.totals(per_doc["conll2003"]), ce.totals(per_doc["conllpp"]))
    assert abs(d - 3.6272577632039282) < 1e-9
