# Feasibility

## Tools

- macOS on Apple silicon, CPU only. uv 0.11.31 (Homebrew), CPython 3.12.13 chosen by uv.
- Pinned in environment/pyproject.toml and locked in environment/uv.lock (49 packages): torch 2.5.1, transformers 4.46.3, tokenizers 0.20.3, safetensors 0.4.5, huggingface-hub 0.26.2, seqeval 1.2.2, numpy 1.26.4, pytest 8.3.3.
- Install commands used (from environment/): `UV_PROJECT_ENVIRONMENT=$PWD/.venv uv lock` then `UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen`. The environment is 555 MB.

## Inputs

| Input | Source | Revision | sha256 |
|---|---|---|---|
| model.safetensors | https://huggingface.co/dslim/bert-base-NER | d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc | b04492186cfb45a64908487a17a9f8d6ddec3a403ef39db5bca688f0fa702a34 |
| config.json | same | same | a5dc77a0d60dadf5645103017f3c7b8ece4ef1b450bc1ea68e17da1d3ae7e515 |
| vocab.txt | same | same | eeaa9875b23b04b4c54ef759d03db9d1ba1554838f8fb26c5d96fa551df93d02 |
| tokenizer_config.json | same | same | 4c052d60b505817149a29e88c5292d7779ddecfadbfc6208729e61403ec558ba |
| special_tokens_map.json | same | same | 303df45a03609e4ead04bc3dc1536d0ab19b5358db685b6f3da123d05ec200e3 |
| added_tokens.json | same | same | 44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a |
| conllpp.txt | https://github.com/ShuhengL/acl2023_conllpp | d9ddf5523d353d64b62ada6656b83850cd79bad1 | bd08b7a49358e54f3f0a41e8431880ce85709e38b08a178f7f5e698d2e98353b |
| non_tabular_conll/eng.testb | same | same | b032c49f0b3f4ef079b63e19be3ab6c52f72e24da5c394e2b15a9d49f3586dcb |
| non_tabular_conll/eng.train | same | same | used for surface-form lookup only |

The model sits in the shared cache under models/dslim-bert-base-NER@<revision>, the data under datasets/acl2023_conllpp-d9ddf55. Neither is copied into the package. Only the safetensors weights are loaded (`use_safetensors=True`, `local_files_only=True`); no remote code.

## Preflight

- Unit tests: `environment/.venv/bin/python -m pytest -q tests` gave 6 passed in 35.34 s (actual local execution, 2026-12-05). One test checks the fresh F1 against seqeval 1.2.2 on a small hand-made case.
- Label format: CoNLL++ uses IOB1 (only 3 B- tags against 5,904 I- tags); the non-tabular test file uses IOB2 (3,413 B- tags). Both pass through the IOB1 to IOB2 conversion, which leaves IOB2 unchanged.
- Documents: 160 in the non-tabular test file, 131 in CoNLL++.
- Compute: the baseline on the development slice runs through `prt heavy`; its wall time is in results/baseline-dev.receipt.json.gz once it finishes.

## Not feasible here

Fine-tuning the paper's 20 models with 5 seeds each, and the original CoNLL-2003 eng.testb with tabular rows, which is not in the data repository.
