# validate

- validate_extension.py: independent validator. Imports no producer code, reparses the raw data, rebuilds the cohort and recomputes every count, F1, recall, D_within and a fresh bootstrap. Writes results/extension-validation.json once; `--dry-run` checks without writing. Standard library only.
- rerun_clean.py: clean rerun of the sealed method, control and mechanism check into results/rerun-1 with bytecode off and empty caches, then compares with run-1 (results/rerun.json). Refuses to overwrite.
