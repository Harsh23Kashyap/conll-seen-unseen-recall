# Gap

## Demonstrated

Liu and Ritter (ACL 2023) annotate CoNLL++, 2020 Reuters news matched to the CoNLL-2003 test set in source, dates and token count (46,587 against 46,435 tokens). They fine-tune more than 20 taggers on CoNLL-2003 train (10 epochs, 5 seeds each) and report entity F1 on both test sets (Table 5). Pre-trained transformers lose little or nothing: BERT-Large goes from 91.77 to 89.93 (-2.01%), mBERT from 91.06 to 87.22 (-4.22%), RoBERTa-Large gains 0.64%. Older models lose more: BiLSTM-CRF drops 20.25%. The authors attribute most of the loss to temporal mismatch between pre-training data and the new text, not to adaptive overfitting from test reuse. Assumptions: same news domain, the first author's labels as gold, one resplit for the test-reuse experiment.

## Reproducible here

The F1 comparison for one public CoNLL-2003-trained checkpoint (dslim/bert-base-NER, BERT-base-cased) on the non-tabular CoNLL-2003 test file and on CoNLL++, by forward pass on CPU. Fine-tuning 20 models with 5 seeds each is out of reach on this laptop and is not attempted. The paper releases no code, so the scorer is written fresh.

## Weakness

The paper reports the drop as one number per model and explains it with pre-training recency, but it does not split the drop by whether a test entity's surface form was already seen in CoNLL-2003 train. CoNLL++ names 2020 people, companies and events, so a larger share of its mentions may be new strings. If so, part of each model's drop is a change in the mix of easy (memorized) and hard (new) mentions, not a loss of skill on either kind. The paper's Table 1 gives entity counts by type but no seen or unseen counts, and the reading at express depth found no such breakdown in the sections read (sections 4.1 to 5 were skimmed, so a breakdown there cannot be ruled out).

## Prior work

Splitting NER test mentions by whether they were seen in training is an existing idea. The source paper cites Augenstein, Derczynski and Bontcheva (2017, "Generalisation in named entity recognition: A quantitative analysis", Computer Speech and Language 44:61 to 83) in its related work on temporal and generalisation studies; that paper was not opened in this stage, so its exact findings are not restated here. Whether Liu and Ritter or later work apply the split to CoNLL++ was not searched (quick depth). The decomposition here is a fresh measurement on CoNLL++ for one checkpoint, not a new method.

## Outcomes

- Useful: the within-bucket recall drop on the evaluation cohort has a 95% interval entirely above 1.0 point (recall falls even for strings of the same seen or unseen kind) or entirely below 1.0 point (the mix change carries the drop).
- Inconclusive: the interval covers 1.0 point.
- Failure: the baseline ordering (CoNLL-2003 F1 above CoNLL++ F1) does not appear for this checkpoint, or unseen recall is not below seen recall on CoNLL-2003, which leaves nothing to decompose.
