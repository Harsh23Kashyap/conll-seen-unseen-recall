# Ideas

## Candidates

1. Mix decomposition of the drop (chosen). Split gold mentions by whether the exact (string, type) pair appears in CoNLL-2003 train. Measure recall in each bucket on both test sets, and ask how much of the overall recall drop is explained by CoNLL++ having a different seen or unseen mix. Cost: one forward pass per test set, already needed for the baseline.
2. Per-type drop. Report dF1 separately for PER, ORG, LOC and MISC, since 2020 news may shift most on ORG and MISC (new companies, events, products). Cheap, but it describes where the drop sits without testing a mechanism.
3. Context swap. Replace unseen CoNLL++ entity strings with seen train strings of the same type and re-tag, to see whether the drop follows the name or the context. Needs care with tokenization and agreement; more than the quick time box allows.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the source paper itself, Liu and Ritter (ACL 2023, arXiv 2212.09747v2), which reports per-model F1 on CoNLL-2003 and CoNLL++ and discusses temporal drift but, in the sections read, no seen or unseen split. The source paper cites Augenstein, Derczynski and Bontcheva (2017) on NER generalisation, which was not opened here; a seen or unseen split is assumed to be prior practice, so any novelty is only its application to CoNLL++ for one checkpoint.

## Chosen hypothesis

Mechanism: a CoNLL-2003-trained BERT-base tagger recalls entity strings it saw in training better than new strings, and CoNLL++ contains a larger share of new strings. The question is whether that mix change alone accounts for the recall drop, or whether recall also falls inside each bucket.

Endpoint: the within-bucket recall drop D_within, in recall points: R_reweighted minus R_++, where R_reweighted applies the CoNLL-2003 seen and unseen bucket recalls to the CoNLL++ bucket shares. The mix part is R_2003 minus R_reweighted; the two parts add up to the total recall drop.

Outcomes on the evaluation cohort (documents with index mod 4 not 0), using the document-bootstrap 95% interval of D_within:

- Within-bucket drift: lower bound above 1.0 point.
- Mix alone: upper bound below 1.0 point.
- Otherwise inconclusive.

Mechanism check: unseen-bucket recall must be lower than seen-bucket recall on CoNLL-2003. If it is not, the mix decomposition has no lever and the result is reported as a failed mechanism check.

Design change before the seal: the first draft used the mix share of the drop (a ratio) with thresholds 0.2 and 0.5. On the development slice its bootstrap interval ran from 0.04 to 1.04 (SD 0.58), and scaling to the 218-document cohort would still leave a half-width near 0.65, wider than the 0.3 gap between the thresholds. The ratio's denominator (the recall drop) is itself noisy, so the endpoint was changed to D_within in points, whose projected half-width at the cohort size is 1.99 points (results/power-check-dev.json). The development slice also showed D_within at 3.63 points, so the hypothesis was fixed after seeing that slice; the evaluation cohort has not been scored.
