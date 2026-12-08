# AMENDMENT-1: mechanism-check interval computed outside the sealed runner

Date: 2026-12-05, after run-1 finished. Sealed files are unchanged.

## What was missing

PROTOCOL.md (Analysis plan) requires the mechanism check "R_2003,unseen below R_2003,seen on the cohort, with the bootstrap interval of the difference excluding 0". The sealed runner (scripts/score_split.py via scripts/run_extension.py) writes bootstrap intervals for delta_f1, recall_drop, mix_share and within_drop only. It does not write an interval for the seen minus unseen recall difference.

## Correction

New script scripts/mechanism_check.py reads results/run-1/per_document.json (the sealed run's first output, unedited) and resamples the 120 CoNLL-2003 cohort documents with replacement, 2,000 resamples, seed 0, percentile 95% interval, using the sealed functions in src/conll_eval.py. Output: results/amendment-1-mechanism/mechanism-check.json. No tagging was repeated.

Difference from the sealed bootstrap: the sealed bootstrap draws CoNLL-2003 and CoNLL++ documents alternately from one random stream, so its CoNLL-2003 draws are not the same as the draws here. The resampling unit, count, seed and interval rule match the protocol.

## Result

R_2003,seen minus R_2003,unseen = 8.85 recall points (1288 of 1344 seen vs 1143 of 1314 unseen), 95% interval 6.09 to 11.63. The interval excludes 0, so the mechanism check passes.

## Effect on the decision

None on the primary endpoint value. The check only decides whether the run can be reported as conclusive; it passes.
