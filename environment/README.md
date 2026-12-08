# Environment setup

1. Install uv (tested with 0.11.31). It fetches CPython 3.12 on first use.
2. From this folder: `UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen`. This installs exactly the versions in uv.lock.
3. Put the inputs in the shared cache (paths are set in src/conll_eval.py):
   - `git clone https://github.com/ShuhengL/acl2023_conllpp <cache>/datasets/acl2023_conllpp-d9ddf55` and `git -C <that folder> checkout d9ddf5523d353d64b62ada6656b83850cd79bad1`.
   - Download config.json, model.safetensors, vocab.txt, tokenizer_config.json, special_tokens_map.json and added_tokens.json from dslim/bert-base-NER at revision d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc into `<cache>/models/dslim-bert-base-NER@d1a3e8f13f8c3566299d95fcfc9a8d2382a9affc` (for example with `huggingface_hub.hf_hub_download(..., revision=..., local_dir=...)`, no token needed).
   - Check every sha256 against FEASIBILITY.md.
4. Tests: `.venv/bin/python -m pytest -q ../tests`.
5. Runs go through the toolkit lock: `cd <toolkit> && python3 -m prt heavy -- python3 <package>/scripts/run_baseline.py`.

The data repository has no LICENSE file; its README invites use to replicate the experiments. Do not redistribute the files.
