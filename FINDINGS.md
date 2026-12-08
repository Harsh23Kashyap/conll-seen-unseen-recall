# Findings

Question: for dslim/bert-base-NER (a BERT-base-cased tagger trained on CoNLL-2003 by a third party), how much of the entity recall drop from CoNLL-2003 test to CoNLL++ (Liu and Ritter, ACL 2023) remains once the share of mentions unseen in CoNLL-2003 train is held fixed?

## Primary result (clean rerun)

The within-bucket drop D_within is 5.65 recall points, 95% document bootstrap interval 2.74 to 8.65 (2,000 resamples, seed 0). The lower bound is above the 1.0 point threshold fixed in PROTOCOL.md, so the outcome is H_drift: recall falls inside the seen and unseen buckets, and the change in mix does not carry the drop.

- Cohort: 120 of 160 CoNLL-2003 test documents and 98 of 131 CoNLL++ documents (index mod 4 not 0); the other 40 and 33 documents were the development slice, used before the seal.
- Total recall drop: 6.81 points, from 91.46% (2,431 of 2,658 gold entities) to 84.65% (2,355 of 2,782).
- Mix part (total drop minus D_within): 1.15 points, so about 17% of the drop (descriptive; this ratio was too noisy on the development slice to serve as the endpoint).
- Evidence: results/run-1/summary.json (actual local execution), reproduced in results/rerun.json (1,577 fields compared, 0 differences) and checked by an independent validator in results/extension-validation.json (27 of 27 checks passed, 6 of 6 planted corruptions rejected).

## Control beside it

The control is the same checkpoint on the CoNLL-2003 cohort, with its seen and unseen recalls reweighted to the CoNLL++ unseen share (62.5%, 1,738 of 2,782 gold mentions, against 49.4%, 1,314 of 2,658, on CoNLL-2003). Reweighted recall is 90.31%, against 84.65% measured on CoNLL++; that gap is D_within.

Per bucket, from the run-1 counts:

- Seen mentions: 95.83% (1,288 of 1,344) on CoNLL-2003, 94.35% (985 of 1,044) on CoNLL++, a 1.48 point drop.
- Unseen mentions: 86.99% (1,143 of 1,314) on CoNLL-2003, 78.83% (1,370 of 1,738) on CoNLL++, an 8.16 point drop.

Most of the within-bucket drop sits in the unseen bucket. Bucket drops are point estimates without intervals.

## Checks

- Mechanism check (AMENDMENT-1.md): seen minus unseen recall on CoNLL-2003 is 8.85 points, interval 6.09 to 11.63, which excludes 0. It passes. The sealed runner did not write this interval, so a separate script computed it from the run-1 counts after the run; no tagging was repeated.
- Unseen-mention floor of 300 per test set: 1,314 and 1,738, met.
- Ordering check: entity F1 90.88 on CoNLL-2003 and 84.65 on CoNLL++, dF1 = -6.85% (interval -9.99% to -3.84%), below 0 as in the paper's BERT rows.

## Relation to the paper

The paper's Table 5 reports dF1 = -4.22% for mBERT and -2.01% for BERT-Large (mean of 5 fine-tuning runs, original test file). Our -6.85% is larger. The setups differ: one third-party BERT-base checkpoint, not a Table 5 row, and the repository's non-tabular CoNLL-2003 test file, which changes absolute F1. The comparison is a difference in setup, not a failed replication. The paper attributes the drop mainly to temporal drift, not adaptive overfitting. Our result agrees with one narrower point: unseen mentions alone do not explain this tagger's drop. It does not show that time is the cause.

## What failed

- The first primary endpoint, the mix share ratio, had a development-slice interval of 0.04 to 1.04, too wide to decide anything. It was replaced by D_within before the seal (results/power-check-dev.json).
- The sealed runner left out the mechanism-check interval; AMENDMENT-1.md records the fix.

## Limits

- One checkpoint, trained by a third party with an undocumented procedure; no seeds to average.
- Power: the projected minimum detectable D_within at 80% power was about 3.85 points; the observed 5.65 is above that, but the interval is still about 6 points wide.
- "Seen" means an exact (string, type) match in CoNLL-2003 train; partial overlap and context are ignored.
- The scorer is our own conlleval-rule implementation, checked against seqeval 1.2.2 on a hand-made case; the paper's scorer is not released.
- The hypothesis direction was set after the development slice gave D_within = 3.63 points.

## Unrun

- The original CoNLL-2003 eng.testb with tabular rows (not in the data repository).
- Any of the paper's own models or its 5-seed fine-tuning.
- Intervals for the per-bucket drops.
- A literature search on seen and unseen splits for CoNLL++ (quick depth).
