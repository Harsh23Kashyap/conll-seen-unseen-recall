"""Clean rerun of the sealed method, control and mechanism check into results/rerun-1, compared to run-1.

Uses the existing locked environment (environment/.venv); no new environment is built. Bytecode is off
(-B, PYTHONDONTWRITEBYTECODE) and Python, Hugging Face and torch caches point at an empty temporary
directory, so no stale .pyc or cached artifact is read. Refuses to overwrite an existing rerun directory.
"""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PKG, "results")
NAME = "rerun-1"
TOL_POINTS = 0.01


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def seal_changes():
    seal = json.load(open(os.path.join(RES, "freeze.json")))["files"]
    return [p for p, d in seal.items() if sha256(os.path.join(PKG, p)) != d]


def run(cmd, env, log):
    start = time.time()
    p = subprocess.run(cmd, cwd=PKG, env=env, capture_output=True, text=True, timeout=3600)
    rec = {"cmd": cmd, "returncode": p.returncode, "seconds": round(time.time() - start, 1),
           "stdout": p.stdout[-6000:], "stderr": p.stderr[-4000:]}
    log.append(rec)
    return rec


def compare(a, b, path, diffs, compared, excluded):
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            p = f"{path}/{k}"
            if k == "seconds":
                excluded.append(p)
                continue
            if k not in a or k not in b:
                diffs.append({"field": p, "run-1": a.get(k), NAME: b.get(k), "rule": "missing"})
                continue
            compare(a[k], b[k], p, diffs, compared, excluded)
    elif isinstance(a, list):
        if len(a) != len(b):
            diffs.append({"field": path, "rule": "length", "run-1": len(a), NAME: len(b)})
            return
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}/{i}", diffs, compared, excluded)
    else:
        compared.append(path)
        exact = isinstance(a, (int, str, bool)) and not isinstance(a, float)
        if exact or isinstance(b, (int, str, bool)) and not isinstance(b, float):
            if a != b:
                diffs.append({"field": path, "run-1": a, NAME: b, "rule": "exact"})
        else:
            # Ratios in 0..1 are compared on the points scale (x100) so one tolerance covers all fields.
            scale = 100.0 if path.endswith(("recall", "recall_seen", "recall_unseen", "unseen_share", "mix_share", "sd")) \
                and abs(a) <= 1.5 else 1.0
            if abs(a - b) * scale > TOL_POINTS:
                diffs.append({"field": path, "run-1": a, NAME: b, "rule": f"abs diff <= {TOL_POINTS} points"})


def main():
    out = os.path.join(RES, NAME)
    if os.path.exists(out) or os.path.exists(os.path.join(RES, "rerun.json")):
        sys.exit(f"refusing to overwrite {out} or results/rerun.json")
    changed = seal_changes()
    if changed:
        sys.exit(f"seal check failed: {changed}")
    tmp = tempfile.mkdtemp(prefix="rerun-cache-")
    py = os.path.join(PKG, "environment/.venv/bin/python")
    env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", ""), "HF_HUB_OFFLINE": "1",
           "TRANSFORMERS_OFFLINE": "1", "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPYCACHEPREFIX": os.path.join(tmp, "pycache"), "HF_HOME": os.path.join(tmp, "hf"),
           "TORCH_HOME": os.path.join(tmp, "torch"), "XDG_CACHE_HOME": os.path.join(tmp, "xdg")}
    log = []
    r1 = run([py, "-B", "scripts/score_split.py", "eval", out], env, log)
    r2 = None
    if r1["returncode"] == 0:
        r2 = run([py, "-B", "-c", "import sys; sys.path.insert(0, 'scripts'); import mechanism_check as m; "
                  f"m.main('{NAME}', '{NAME}-mechanism')"], env, log)
    with gzip.open(os.path.join(RES, NAME + ".receipt.json.gz"), "xt") as f:
        json.dump({"env_names": sorted(env), "runs": log}, f)
    diffs, compared, excluded = [], [], []
    pairs = [("run-1/summary.json", f"{NAME}/summary.json"),
             ("run-1/per_document.json", f"{NAME}/per_document.json"),
             ("amendment-1-mechanism/mechanism-check.json", f"{NAME}-mechanism/mechanism-check.json")]
    for old, new in pairs:
        pn = os.path.join(RES, new)
        if not os.path.exists(pn):
            diffs.append({"field": new, "rule": "missing output"})
            continue
        a, b = json.load(open(os.path.join(RES, old))), json.load(open(pn))
        a.pop("source", None), b.pop("source", None)
        compare(a, b, old.split("/")[0] + "|" + new, diffs, compared, excluded)
    rec = {"label": "clean rerun",
           "environment": "existing locked environment/.venv (uv.lock sealed in results/freeze.json, no rebuild); "
                          "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX, HF_HOME, TORCH_HOME and "
                          "XDG_CACHE_HOME set to an empty temporary directory; HF offline; model and data read "
                          "from the shared cache by path",
           "commands": [" ".join(x["cmd"]) for x in log],
           "returncodes": [x["returncode"] for x in log],
           "seconds": [x["seconds"] for x in log],
           "compared": compared, "excluded_fields": sorted(set(excluded)) + ["mechanism-check source path"],
           "tolerances": {"counts, documents, booleans": "exact",
                          "F1, D_within and every other float": f"abs diff <= {TOL_POINTS} points "
                                                                  "(0..1 ratios scaled by 100)"},
           "matched": not diffs and all(x["returncode"] == 0 for x in log) and r2 is not None,
           "differences": diffs}
    with open(os.path.join(RES, "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "returncodes", "seconds")}), len(compared), "fields compared,",
          len(diffs), "differences")
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
