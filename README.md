# Seen and unseen mentions in the CoNLL++ recall drop

[Open the study and case explorer](https://harsh23kashyap.github.io/conll-seen-unseen-recall/)


This project measures how much of one named entity tagger's recall drop on CoNLL++ (Liu and Ritter, ACL 2023, arXiv 2212.09747v2) is left once the share of mentions unseen in CoNLL-2003 train is held fixed.

## Question

For dslim/bert-base-NER (BERT-base-cased trained on CoNLL-2003 by a third party), how much of the entity recall drop from the CoNLL-2003 test set to CoNLL++ remains when the unseen-mention share is held at the CoNLL++ value?

## Finding

- Cohort: 120 of 160 CoNLL-2003 test documents and 98 of 131 CoNLL++ documents; the other 40 and 33 were a development slice used before the protocol was sealed.
- Recall fell 6.81 points, from 91.46% (2,431 of 2,658 gold entities) to 84.65% (2,355 of 2,782).
- Control: CoNLL-2003 recall reweighted to the CoNLL++ unseen share (62.5%, 1,738 of 2,782, against 49.4%, 1,314 of 2,658) is 90.31%.
- The drop left inside the seen and unseen buckets, D_within, is 5.65 points, 95% document bootstrap interval 2.74 to 8.65. The lower bound is above the 1.0 point threshold set before the run, so the change in mix does not carry the drop. The mix part is 1.15 points.
- Seen-mention recall fell 1.48 points and unseen-mention recall 8.16 points (point estimates, no intervals).

FINDINGS.md, CLAIMS.md and claims.json give every number with its source.

## What was reproduced, extended and built

- Reproduced (development slice, different checkpoint): the paper's F1 drop direction. On the cohort, F1 is 90.88 on CoNLL-2003 and 84.65 on CoNLL++, dF1 -6.85%; the paper's Table 5 gives -4.22% for mBERT and -2.01% for BERT-Large with other models and the original test file, so this is a setup difference, not a replication of those rows.
- Extended and measured: the seen and unseen split of recall and the reweighted control, under a sealed protocol (PROTOCOL.md, results/freeze.json), with an independent validator and a clean rerun.
- Application (website/): a document desk. Pick any of the 120 plus 98 cohort documents, compare it with another document or a whole cohort, and download a case record that website/tools/check_export.py checks.

## How to run

Environment (from `environment/`, uv 0.11.31, CPython 3.12):

```
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen
```

Inputs: see environment/README.md for the CoNLL++ repository commit and the checkpoint revision, with sha256 values in FEASIBILITY.md. They live in a shared `cache/` folder two levels above this one.

- Tests: `environment/.venv/bin/python -m pytest -q tests`
- Primary run (heavy, refuses to overwrite): `python3 scripts/run_extension.py run-1`
- Mechanism check (refuses an existing output folder): `python3 scripts/mechanism_check.py`
- Validator (standard library only; `--dry-run` checks without writing): `python3 validate/validate_extension.py --dry-run`
- Clean rerun (refuses to overwrite results/rerun-1): `python3 validate/rerun_clean.py`
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

Each claim in claims.json carries one label: `clean rerun` (reproduced by validate/rerun_clean.py, 1,577 fields, 0 differences), `separately implemented local validation` (validate/validate_extension.py, 27 of 27 checks, 6 of 6 planted corruptions rejected), `actual local execution`, `locally frozen` or `unrun`.

## Limits

- One checkpoint with an undocumented training procedure; no seeds to average.
- "Seen" is an exact (string, type) match against CoNLL-2003 train; partial overlap and context are ignored, and a softer measure could move part of D_within into the mix part.
- The CoNLL-2003 side uses the data repository's non-tabular test file, not the original eng.testb.
- The scorer is our own conlleval-rule implementation, checked against seqeval 1.2.2 on a hand-made case.
- The hypothesis direction was set after the development slice gave D_within = 3.63 points.
- Not run: the paper's own models and 5-seed fine-tuning, intervals for the per-bucket drops, a literature search.

## Licenses and credits

Our code is MIT (LICENSE). The tagger is MIT and is not redistributed. The CoNLL++ data repository has no license file; it is used for replication as its README invites and is not redistributed. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Assistance and affiliation

Written and run by Harsh Kashyap with help from AI coding assistants; every number comes from the runs in results/. This project is not affiliated with or endorsed by the paper's authors or their institution.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
