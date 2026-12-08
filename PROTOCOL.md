# Protocol: does the seen and unseen mix explain the CoNLL++ recall drop for a BERT-base tagger?

## Status at registration

UNRUN; locally frozen on 2026-12-05. The development slice (documents with index mod 4 equal to 0) was scored for the baseline and the power check. The evaluation cohort has not been scored. Sealed files: this protocol, src/conll_eval.py, scripts/score_split.py, scripts/run_extension.py, tests/test_conll_eval.py, tests/test_runners.py, environment/pyproject.toml, environment/uv.lock.

## Question

For dslim/bert-base-NER, a BERT-base-cased tagger trained on CoNLL-2003, how much of its entity recall drop from the CoNLL-2003 test set to CoNLL++ (Liu and Ritter, ACL 2023) remains once the change in the share of mentions unseen in CoNLL-2003 train is held fixed?

## Hypothesis

Mechanism: the tagger recalls (string, type) pairs it saw in training better than new pairs, and CoNLL++ has a larger unseen share. H_drift: recall also falls inside the seen and unseen buckets, so the within-bucket drop D_within is above 1.0 recall point. H_mix: the mix change carries the drop, D_within below 1.0 point. The development slice gave D_within = 3.63 points, so the hypothesis direction was set after seeing that slice.

## Data

- CoNLL-2003 side: non_tabular_conll/eng.testb from https://github.com/ShuhengL/acl2023_conllpp at d9ddf5523d353d64b62ada6656b83850cd79bad1 (sha256 b032c49f...6dcb), 160 documents, IOB2.
- CoNLL++: conllpp.txt from the same commit (sha256 bd08b7a4...353b), 131 documents, IOB1 converted to IOB2.
- Seen set: every gold (string, type) pair in non_tabular_conll/eng.train.
- The runner checks both test-file hashes and stops on a mismatch.

## Evaluation cohort

Fixed rule: in each file, documents whose 0-based index mod 4 is not 0: 120 of 160 CoNLL-2003 documents and 98 of 131 CoNLL++ documents, 218 in total. The development slice (40 and 33 documents) was used before the seal and is excluded. The power check (results/power-check-dev.json) projects that 217 documents are needed for a 95% half-width of 2.0 points, so the full cohort of 218 is the smallest that clears the precision floor; no subsample is taken.

## Methods

Model dslim/bert-base-NER, revision d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc, safetensors weights, local files only, eval mode, CPU, batch 32. Each word takes the argmax label of its first subword; words beyond 512 pieces get O. Predictions are converted to IOB2. Entities are exact (start, end, type) spans with conlleval rules. Per document the runner stores true positives, predicted and gold counts, and gold and hit counts in the seen and unseen buckets. Command: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_extension.py run-1`.

## Control

The comparison is the same checkpoint on the CoNLL-2003 cohort documents, with its bucket recalls reweighted to the CoNLL++ bucket shares (a standardisation control). This is the strongest control available with equal information: same model, same scorer, same seen set, and only the mix moved. No other tagger is run.

## Primary endpoint

D_within = 100 x (R_reweighted minus R_++), where R_reweighted = (1 minus u_++) x R_2003,seen + u_++ x R_2003,unseen and u_++ is the unseen share of CoNLL++ gold mentions. Numerical targets: H_drift if the 95% interval's lower bound is above 1.0; H_mix if the upper bound is below 1.0.

## Analysis plan

- Independent unit: the document. Mentions cluster within documents, so intervals come from a document bootstrap, resampling documents with replacement inside each test set, 2,000 resamples, seed 0, percentile 95% interval.
- Minimum detectable effect: projected bootstrap SD at 218 documents is 1.02 points (dev SD 1.76 scaled by the square root of 73/218). With a threshold of 1.0, D_within must be about 3.85 points for 80% power. The dev estimate (3.63) sits just under that, so power is below 80% for an effect of the dev size.
- Discordant-pair floor: not applicable (no paired per-item comparison between two systems); the floor used instead is at least 300 unseen gold mentions in each test set's cohort, else inconclusive.
- Equivalence margin for a tie: 1.0 recall point; H_mix is the tie-side outcome.
- Inconclusive: the interval covers 1.0, the unseen-mention floor is not met, or the mechanism check fails.
- Mechanism check: R_2003,unseen below R_2003,seen on the cohort, with the bootstrap interval of the difference excluding 0. Failure means the result is reported as a failed mechanism check, not as H_mix.
- Ordering check: dF1 = (F1_++ minus F1_2003) / F1_2003 x 100 below 0, as in the paper's Table 5 BERT rows.
- Deterministic forward pass, so there are no seeds beyond the bootstrap seed.

## Secondary measures

Entity F1 on each cohort, dF1 and its interval, total recall drop, mix part (total drop minus D_within), unseen shares, per-bucket recalls, the mix share ratio (descriptive only, as it was too noisy on the development slice), and wall time per test set.

## Costs

One forward pass over 1,262 CoNLL++ sentences and 1,328 CoNLL-2003 sentences in the cohort, on CPU. The development slice took 23.1 s and 28.0 s for the two files and 68.6 s with model load, so the cohort is expected to take about 3 minutes (estimate scaled from the slice, not measured). No paid service, no network during the run (HF_HUB_OFFLINE=1).

## Rerun tolerance

A clean rerun must reproduce every count in summary.json exactly. F1 and D_within may differ by at most 0.01 points (floating-point order in CPU kernels); larger differences are a rerun failure.

## Failure handling

The runner refuses to start if results/freeze.json is missing or any sealed file changed, and refuses to write into an existing run directory. A failed attempt keeps its directory and gzip receipt; a correction goes in AMENDMENT-1.md with a new run name (run-2). An input hash mismatch stops the run before tagging.

## Validation scope

Validated: the span scorer against seqeval 1.2.2 on a hand-made case, the IOB1 to IOB2 conversion, the document split sizes, the decomposition identities, and the runners' seal and overwrite refusals (11 tests). Not validated: the checkpoint's own training data and procedure (third-party), and agreement with the paper's scorer, which is not released.

## Unrun

- The primary run on the evaluation cohort (command under Methods).
- The original CoNLL-2003 eng.testb with tabular rows (not in the data repository; would need a separate public source).
- Any of the paper's own 20 models or 5-seed fine-tuning.
- A literature search on seen and unseen splits for CoNLL++ (quick depth).
- The baseline ran with src/conll_eval.py before within_drop was added; tests/test_conll_eval.py checks the new function against the power-check value on the same dev counts.
