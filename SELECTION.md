# Paper selection

Depth: express. Two candidates were shortlisted and the first one that passed the gate was taken, as the time box asks. No survey of the full publication list was done.

Gate: verified authorship; open-access paper; public data with stated terms; CPU-only Apple laptop with free pip tools; primary experiment under about 15 minutes per run (30 minutes with the clean rerun), with no LLM generation and no paid API; a scale at which the effect still shows.

## Candidate 1: Do CoNLL-2003 Named Entity Taggers Still Work Well in 2023?

- Venue and year: ACL 2023 (arXiv 2212.09747v2, updated 2023-07-12)
- Authors: Shuheng Liu and Alan Ritter (Ritter is last of 2 authors; both at Georgia Tech per the paper header). arXiv metadata lists the same 2 authors.
- Open access: https://arxiv.org/abs/2212.09747v2
- Code: none released. The repository https://github.com/ShuhengL/acl2023_conllpp (commit d9ddf5523d353d64b62ada6656b83850cd79bad1) holds only data and annotation guidelines.
- Data: CoNLL++ test set (2020 Reuters articles, 46,587 tokens per the paper's Table 1), a resplit CoNLL-2003, and a CoNLL-2003 test set with tabular data removed. The repository has no LICENSE file. Its README states: "We welcome researchers to use our datasets to replicate our experiments and evaluate their models." CoNLL-2003 itself is Reuters text under the Reuters research-use terms. Condition: the data stays in the shared cache, is never redistributed, and only aggregate scores and short derived counts are published.
- Model for the CPU run: a public checkpoint already fine-tuned on CoNLL-2003 (dslim/bert-base-NER, MIT license, safetensors weights, revision d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc). This replaces the paper's own 10-epoch fine-tuning with 5 seeds, which does not fit on a CPU in 15 minutes.
- Gate:
  - Authorship: pass
  - Access: pass (arXiv PDF and LaTeX source)
  - Artifact: partial. No code, so the evaluation (seqeval entity-level F1 and the paper's percentage change formula) is written fresh.
  - Data: pass with the condition above
  - Compute fit: pass. Tagging about 3,453 CoNLL-2003 test sentences plus the CoNLL++ sentences with one BERT-base model is a forward pass only, estimated at 3 to 5 minutes per run on CPU (estimate, not measured).
  - Scale: pass. The effect is a per-model F1 change between two test sets, measured at full test-set size.
- Substance scores: scientific value 22/30, centrality 22/25 (Ritter is senior author; NER generalization over time is core to his information-extraction work), headroom 15/20 (no BERT-base-cased row in the paper's 20-model table, and no code, so an independent evaluation adds something), scale invariance 14/15, application and fit 8/10. Total 81/100.

## Candidate 2: Having Beer after Prayer? Measuring Cultural Bias in Large Language Models

- Venue and year: ACL 2024 (https://aclanthology.org/2024.acl-long.862)
- Authors: Tarek Naous, Michael Ryan, Alan Ritter, Wei Xu (Ritter third of 4, per the repository citation; affiliations not verified in this stage)
- Code and data: https://github.com/tareknaous/camel, MIT License (LICENSE file read: "Copyright (c) 2025 Tarek Naous")
- Gate: not evaluated further. Candidate 1 passed first, so this one was not opened per the speed rule. Masked-LM scoring of every prompt against every entity may exceed 15 minutes on CPU without subsampling; that was not checked.
- Substance scores: not scored.

## Chosen paper

Chosen paper: Do CoNLL-2003 Named Entity Taggers Still Work Well in 2023? (Liu and Ritter, ACL 2023). It was the first candidate to pass the gate. Its primary measurement (F1 on CoNLL-2003 test against F1 on CoNLL++, and the percentage change) runs as one forward pass on CPU with pip packages and public data.
