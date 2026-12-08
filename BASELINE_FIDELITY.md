# Baseline fidelity

Written on 2026-12-05 before the baseline ran. The Verdict section was added after the run.

## Reported

Liu and Ritter (ACL 2023, arXiv 2212.09747v2), Appendix C.1, Table 5: entity F1 on the CoNLL-2003 test set and on CoNLL++ for models fine-tuned on CoNLL-2003, mean of 5 runs. The two BERT-family rows closest to the checkpoint used here:

- mBERT: 91.06 (SD 0.42) on CoNLL-2003, 87.22 (SD 0.56) on CoNLL++, dF1 = -4.22%
- BERT-Large: 91.77 (SD 0.20) on CoNLL-2003, 89.93 (SD 0.74) on CoNLL++, dF1 = -2.01%

The ordering the paper reports for both rows is F1 on CoNLL-2003 above F1 on CoNLL++. The authors release data only, no code, outputs, logs or checkpoints, so no released-output replay is possible.

## Ours

- Model: dslim/bert-base-NER at revision d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc (BERT-base-cased fine-tuned on CoNLL-2003 by a third party, MIT license). One checkpoint, no fine-tuning by us, no seeds to average. BERT-base-cased is not a row in Table 5.
- CoNLL-2003 side: the repository's non-tabular test file (non_tabular_conll/eng.testb, 3,413 gold entities, 160 documents), not the original eng.testb. The paper's footnote 1 says removing tabular data did not change the Figure 2 conclusions; it does change the absolute F1.
- CoNLL++ side: conllpp.txt (131 documents), IOB1 tags converted to IOB2 before scoring.
- Prediction: first subword per word, argmax label, 512-piece truncation.
- Metric: exact-match entity F1 with conlleval span rules, written fresh in src/conll_eval.py and cross-checked against seqeval 1.2.2 in tests.
- Slice: development slice only, documents whose index mod 4 equals 0 in each file (40 of 160 CoNLL-2003 documents, 33 of 131 CoNLL++ documents). The other documents form the evaluation cohort and are not scored before the seal.

## Tolerance

Fixed before running, on the development slice:

1. Ordering: F1 on CoNLL-2003 dev slice is above F1 on CoNLL++ dev slice (dF1 below 0). This is the pass condition.
2. Magnitude: dF1 between -8.0% and 0.0%. The paper's BERT-family rows sit at -4.22% and -2.01%; the wider band allows for the smaller slice, a different BERT size, and the non-tabular test file.
3. Sanity: CoNLL-2003 dev-slice F1 between 85 and 95.

If 1 fails, the baseline is a discrepancy and the extension is redesigned before the seal. If 2 or 3 fail but 1 holds, the run is recorded as a partial match with the reason.

## Verdict

Run on 2026-12-05 through `prt heavy` (actual local execution, development slice only). Receipt: results/baseline-dev.receipt.json.gz (return code 0, 68.6 s wall time including model load). Outputs: results/baseline-dev/summary.json and per_document.json.

- CoNLL-2003 non-tabular, 40 documents: F1 91.21 (690 correct of 758 predicted and 755 gold entities).
- CoNLL++, 33 documents: F1 86.46 (1,060 correct of 1,227 predicted and 1,225 gold entities).
- dF1 = -5.21%, document bootstrap 95% interval -8.24% to -1.76% (2,000 resamples).

Against the tolerance: 1, ordering holds (91.21 above 86.46, and the interval excludes 0); 2, -5.21% lies inside -8.0% to 0.0%; 3, 91.21 lies inside 85 to 95. Verdict: within tolerance. The point estimate sits below the paper's mBERT row (-4.22%) and below BERT-Large (-2.01%), but the dev-slice interval covers both, so the slice cannot rank this checkpoint against those rows.
