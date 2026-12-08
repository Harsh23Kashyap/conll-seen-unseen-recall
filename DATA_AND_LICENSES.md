# Data and licenses

| Item | Source and version | License | How it is used here |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/ source) | this project | MIT (LICENSE) | Published |
| CoNLL++ and the repository's CoNLL-2003 files (conllpp.txt, non_tabular_conll/eng.testb, non_tabular_conll/eng.train) | https://github.com/ShuhengL/acl2023_conllpp at commit d9ddf5523d353d64b62ada6656b83850cd79bad1 | No license file; the README invites use to replicate the experiments | Read from a local cache; not redistributed. Results and the site show only aggregate and per-document counts, no text or tokens |
| dslim/bert-base-NER | https://huggingface.co/dslim/bert-base-NER at revision d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc | MIT | Tagger, loaded from safetensors; weights not redistributed |
| Liu and Ritter, ACL 2023 | https://arxiv.org/abs/2212.09747v2 | arXiv distribution license | Read and cited; not redistributed |
| Python dependencies (torch 2.5.1, transformers 4.46.3, tokenizers 0.20.3, safetensors 0.4.5, huggingface-hub 0.26.2, seqeval 1.2.2, numpy 1.26.4, pytest 8.3.3) | PyPI, pinned in environment/uv.lock | Their own licenses | Installed locally, not copied |
| Vite and TypeScript | npm, pinned in website/package-lock.json | MIT | Site build tools |

sha256 values for the data files and the checkpoint are in SOURCES.md and FEASIBILITY.md.
