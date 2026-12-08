# scripts

- run_baseline.py: development-slice baseline (40 CoNLL-2003 and 33 CoNLL++ documents), run before the seal.
- power_check.py: development-slice power check that replaced the mix share endpoint with D_within (results/power-check-dev.json).
- run_extension.py: primary run on the evaluation cohort. Checks the seal in results/freeze.json, refuses to overwrite, writes a gzip receipt. Sealed, so its absolute toolkit path on sys.path is left as is.
- score_split.py: tags one split of both test sets with the pinned checkpoint and writes per-document counts and a summary; refuses to overwrite; called by run_extension.py and the clean rerun.
- mechanism_check.py: AMENDMENT-1, the seen minus unseen recall interval on CoNLL-2003 from run-1 counts. No tagging.
