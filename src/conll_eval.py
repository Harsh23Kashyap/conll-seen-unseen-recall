"""Read CoNLL files, tag them with a token-classification checkpoint, and score entity spans."""
import hashlib
import json
import os
import random

ROOT = "../../cache"
DATA = os.path.join(ROOT, "datasets/acl2023_conllpp-d9ddf55/dataset")
MODEL = os.path.join(ROOT, "models/dslim-bert-base-NER@d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc")
FILES = {
    "conll2003": os.path.join(DATA, "non_tabular_conll/eng.testb"),
    "conllpp": os.path.join(DATA, "conllpp.txt"),
    "train": os.path.join(DATA, "non_tabular_conll/eng.train"),
}
EXPECTED_SHA256 = {
    "conll2003": "b032c49f0b3f4ef079b63e19be3ab6c52f72e24da5c394e2b15a9d49f3586dcb",
    "conllpp": "bd08b7a49358e54f3f0a41e8431880ce85709e38b08a178f7f5e698d2e98353b",
}
SPLIT_MODULUS = 4


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_conll(path):
    """Return documents; each is a list of sentences; each sentence is (words, tags)."""
    docs, doc, words, tags = [], None, [], []

    def flush():
        nonlocal words, tags, doc
        if words:
            if doc is None:
                doc = []
                docs.append(doc)
            doc.append((words, tags))
        words, tags = [], []

    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if not parts:
                flush()
                continue
            if parts[0] == "-DOCSTART-":
                flush()
                doc = []
                docs.append(doc)
                continue
            words.append(parts[0])
            tags.append(parts[-1])
    flush()
    return [d for d in docs if d]


def iob1_to_iob2(tags):
    out, prev = [], "O"
    for t in tags:
        if t.startswith("I-") and (prev == "O" or prev[2:] != t[2:]):
            t = "B-" + t[2:]
        out.append(t)
        prev = t
    return out


def spans(tags):
    """Entity spans (start, end_exclusive, type) from IOB2 tags; a stray I- opens a span (conlleval rule)."""
    out, start, kind = [], None, None
    for i, t in enumerate(list(tags) + ["O"]):
        boundary = t == "O" or t.startswith("B-") or (t.startswith("I-") and t[2:] != kind)
        if boundary and start is not None:
            out.append((start, i, kind))
            start, kind = None, None
        if t != "O" and start is None:
            start, kind = i, t[2:]
    return out


def split_docs(docs, part):
    """Fixed rule: document index mod 4 == 0 is the development slice, the rest is the evaluation cohort."""
    keep = (lambda i: i % SPLIT_MODULUS == 0) if part == "dev" else (lambda i: i % SPLIT_MODULUS != 0)
    if part not in ("dev", "eval"):
        raise ValueError(part)
    return [d for i, d in enumerate(docs) if keep(i)]


def train_surface_forms():
    forms = set()
    for doc in read_conll(FILES["train"]):
        for words, tags in doc:
            for s, e, k in spans(iob1_to_iob2(tags)):
                forms.add((" ".join(words[s:e]), k))
    return forms


def load_tagger():
    import torch
    from transformers import AutoModelForTokenClassification, AutoTokenizer
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = AutoModelForTokenClassification.from_pretrained(MODEL, local_files_only=True, use_safetensors=True)
    model.eval()
    return tok, model


def tag_sentences(sentences, tok, model, batch_size=32):
    """First-subword prediction per word; words cut by the 512-piece limit get 'O'."""
    import torch
    id2label = model.config.id2label
    preds = []
    for b in range(0, len(sentences), batch_size):
        batch = sentences[b:b + batch_size]
        enc = tok(batch, is_split_into_words=True, truncation=True, max_length=512, padding=True, return_tensors="pt")
        with torch.no_grad():
            logits = model(**enc).logits
        best = logits.argmax(-1).tolist()
        for j, words in enumerate(batch):
            out, seen = ["O"] * len(words), set()
            for pos, w in enumerate(enc.word_ids(j)):
                if w is not None and w not in seen:
                    seen.add(w)
                    out[w] = id2label[best[j][pos]]
            preds.append(iob1_to_iob2(out))
    return preds


def score_document(gold_sents, pred_sents, train_forms):
    """Counts per document: tp, n_pred, n_gold, and gold/hit counts split by seen or unseen surface form."""
    c = {"tp": 0, "n_pred": 0, "n_gold": 0, "gold_seen": 0, "hit_seen": 0, "gold_unseen": 0, "hit_unseen": 0}
    for (words, gold), pred in zip(gold_sents, pred_sents):
        g = set(spans(iob1_to_iob2(gold)))
        p = set(spans(pred))
        c["tp"] += len(g & p)
        c["n_pred"] += len(p)
        c["n_gold"] += len(g)
        for s, e, k in g:
            bucket = "seen" if (" ".join(words[s:e]), k) in train_forms else "unseen"
            c["gold_" + bucket] += 1
            c["hit_" + bucket] += (s, e, k) in p
    return c


def totals(doc_counts):
    t = {}
    for c in doc_counts:
        for k, v in c.items():
            t[k] = t.get(k, 0) + v
    return t


def f1(t):
    p = t["tp"] / t["n_pred"] if t["n_pred"] else 0.0
    r = t["tp"] / t["n_gold"] if t["n_gold"] else 0.0
    return 100 * 2 * p * r / (p + r) if p + r else 0.0


def delta_f1(old, new):
    return 100 * (f1(new) - f1(old)) / f1(old)


def recall(t, bucket=None):
    if bucket is None:
        return t["tp"] / t["n_gold"]
    return t["hit_" + bucket] / t["gold_" + bucket] if t["gold_" + bucket] else 0.0


def mix_share(old, new):
    """Share of the recall drop explained by the seen/unseen mix: old bucket recalls weighted by new bucket shares."""
    w_unseen = new["gold_unseen"] / new["n_gold"]
    reweighted = (1 - w_unseen) * recall(old, "seen") + w_unseen * recall(old, "unseen")
    drop = recall(old) - recall(new)
    return (recall(old) - reweighted) / drop if drop else float("nan")


def within_drop(old, new):
    """Recall points lost at a fixed seen/unseen mix: reweighted CoNLL-2003 recall minus CoNLL++ recall."""
    w_unseen = new["gold_unseen"] / new["n_gold"]
    reweighted = (1 - w_unseen) * recall(old, "seen") + w_unseen * recall(old, "unseen")
    return 100 * (reweighted - recall(new))


def bootstrap(old_docs, new_docs, n=2000, seed=0):
    """Resample documents with replacement inside each test set; return draws of dF1, recall drop and mix share."""
    rng = random.Random(seed)
    out = {"delta_f1": [], "recall_drop": [], "mix_share": [], "within_drop": []}
    for _ in range(n):
        o = totals(rng.choices(old_docs, k=len(old_docs)))
        w = totals(rng.choices(new_docs, k=len(new_docs)))
        out["delta_f1"].append(delta_f1(o, w))
        out["recall_drop"].append(100 * (recall(o) - recall(w)))
        out["mix_share"].append(mix_share(o, w))
        out["within_drop"].append(within_drop(o, w))
    return out


def interval(values, level=0.95):
    v = sorted(x for x in values if x == x)
    lo = v[int((1 - level) / 2 * len(v))]
    hi = v[min(len(v) - 1, int((1 + level) / 2 * len(v)))]
    return [lo, hi]


def dump(obj):
    return json.dumps(obj, indent=1, sort_keys=True) + "\n"
