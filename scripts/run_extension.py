"""Primary run on the evaluation cohort. Checks the seal, refuses to overwrite, keeps a gzip receipt."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402


def main(name="run-1"):
    if not os.path.exists(os.path.join(PKG, "results/freeze.json")):
        sys.exit("no seal: results/freeze.json is missing")
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    out = os.path.join(PKG, "results", name)
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    py = os.path.join(PKG, "environment/.venv/bin/python")
    env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", ""), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    script = os.path.join(PKG, "scripts/score_split.py")
    r = integrity.run_with_receipt([py, script, "eval", out], os.path.join(PKG, "results", name + ".receipt.json.gz"),
                                   cwd=PKG, timeout=3600, env=env, inputs=[script, os.path.join(PKG, "src/conll_eval.py")])
    integrity.append_progress(os.path.join(PKG, "results/progress.jsonl"),
                              {"run": name, "returncode": r["returncode"], "seconds": r["seconds"]})
    print(r["stdout"][-4000:], r["stderr"][-2000:], "rc", r["returncode"])
    return 0 if r["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
