# tests

- test_conll_eval.py: 8 tests of the scorer on hand-made cases (IOB conversion, span counts against seqeval 1.2.2, the seen and unseen split, D_within and the mix share).
- test_runners.py: 3 tests of runner guards (no run without a valid seal, no overwrite, exclusive score_split outputs).

Run from the package folder: `environment/.venv/bin/python -m pytest -q tests` (11 tests passed before the seal).
