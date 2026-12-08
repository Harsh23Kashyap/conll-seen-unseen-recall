# Claims

Every sentence and number for the site or the email. Machine-readable copy with display values: claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | For dslim/bert-base-NER, the recall drop from CoNLL-2003 to CoNLL++ left after holding the unseen-mention share fixed is 5.65 points, 95% interval 2.74 to 8.65. | clean rerun | results/run-1/summary.json (within_drop_points, bootstrap.within_drop), results/rerun.json |
| C2 | The lower bound is above the 1.0 point threshold fixed before the run, so the change in mix does not carry the drop. | clean rerun | PROTOCOL.md, results/extension-run.json |
| C3 | Entity recall fell 6.81 points, from 91.46% (2,431 of 2,658 gold entities) to 84.65% (2,355 of 2,782). | clean rerun | results/run-1/summary.json |
| C4 | The mix part is 1.15 points, about 17% of the drop. | clean rerun | results/run-1/summary.json (mix_part_points, mix_share) |
| C5 | The cohort is 120 of 160 CoNLL-2003 test documents and 98 of 131 CoNLL++ documents; the other 40 and 33 were a development slice used before the seal. | locally frozen | PROTOCOL.md, results/run-1/summary.json |
| C6 | Unseen mentions are 49.4% of gold on CoNLL-2003 (1,314 of 2,658) and 62.5% on CoNLL++ (1,738 of 2,782). | clean rerun | results/run-1/summary.json |
| C7 | Control: CoNLL-2003 recall reweighted to the CoNLL++ unseen share is 90.31%, against 84.65% measured on CoNLL++. | clean rerun | results/run-1/summary.json (counts) |
| C8 | Seen-mention recall went from 95.83% (1,288 of 1,344) to 94.35% (985 of 1,044), a 1.48 point drop; unseen-mention recall went from 86.99% (1,143 of 1,314) to 78.83% (1,370 of 1,738), an 8.16 point drop. | clean rerun | results/run-1/summary.json (counts) |
| C9 | Mechanism check: seen minus unseen recall on CoNLL-2003 is 8.85 points, interval 6.09 to 11.63, computed after the run from the run-1 counts. | actual local execution | results/amendment-1-mechanism/mechanism-check.json, AMENDMENT-1.md |
| C10 | Entity F1 is 90.88 on CoNLL-2003 and 84.65 on CoNLL++, dF1 = -6.85% (interval -9.99% to -3.84%). | clean rerun | results/run-1/summary.json |
| C11 | The paper reports dF1 of -4.22% for mBERT and -2.01% for BERT-Large; our larger drop comes from a different setup (one third-party BERT-base checkpoint and the non-tabular test file), not a failed replication. | actual local execution | BASELINE_FIDELITY.md, SOURCES.md |
| C12 | An independent validator passed 27 of 27 checks and rejected 6 of 6 planted corruptions; a clean rerun compared 1,577 fields with 0 differences. | separately implemented local validation | results/extension-validation.json, results/rerun.json |
| C13 | The first endpoint, the mix share ratio, had a development-slice interval of 0.04 to 1.04 and was replaced before the seal. | actual local execution | results/power-check-dev.json |
| C14 | Not run: the original tabular eng.testb, the paper's own models and 5-seed fine-tuning, intervals for the per-bucket drops, and a literature search. | unrun | PROTOCOL.md |

C7 and C8 are derived from the stored counts in results/run-1/summary.json; the reweighted recall is (1,044 / 2,782) x (1,288 / 1,344) + (1,738 / 2,782) x (1,143 / 1,314).
