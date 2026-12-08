# Substance

## What an expert learns

For one BERT-base CoNLL-2003 tagger, a larger share of unseen mentions in CoNLL++ explains only 1.15 of its 6.81 point recall drop; 5.65 points (interval 2.74 to 8.65) remain within the seen and unseen buckets, and most of that sits in unseen mentions (8.16 points against 1.48 for seen).

## Strongest objection

"Seen" is an exact (string, type) match against CoNLL-2003 train, so a CoNLL++ mention that is new as a string but shares a surname, an organisation suffix or a context pattern with training data counts as unseen. A finer novelty measure could move part of the within-bucket drop into the mix part. The result also rests on one third-party checkpoint and the non-tabular test file, so it does not say how the paper's 5-seed models would split.

## Auditor verdict

Accept. All 14 claims in claims.json trace to a results file or a sealed document, and every display value appears in the built site. The primary result (D_within 5.65 points, interval 2.74 to 8.65, from 120 and 98 documents) has a matched clean rerun (1,577 fields, 0 differences) and an independent validator (27 of 27 checks, 6 of 6 planted corruptions rejected). The strongest objection above stands and is stated on the site. One wording caveat: claim C11 says the larger F1 drop "comes from a different setup"; that cause was not tested, and the full-run interval (-9.99% to -3.84%) covers the paper's mBERT row (-4.22%), so "larger than both rows" holds only for the point estimate. The site body softens this to "we read it as a difference in setup".
