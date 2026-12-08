"""Baseline on the development slice only, with a gzip receipt."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

out = os.path.join(PKG, "results/baseline-dev")
if os.path.exists(out):
    sys.exit(f"refusing to overwrite {out}")
py = os.path.join(PKG, "environment/.venv/bin/python")
env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", ""), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
r = integrity.run_with_receipt([py, os.path.join(PKG, "scripts/score_split.py"), "dev", out],
                               os.path.join(PKG, "results/baseline-dev.receipt.json.gz"), cwd=PKG, timeout=1800, env=env)
print(r["stdout"][-4000:], r["stderr"][-2000:], "rc", r["returncode"], "seconds", r["seconds"])
sys.exit(0 if r["returncode"] == 0 else 1)
