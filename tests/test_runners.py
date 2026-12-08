import importlib.util
import json
import os

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, "scripts", name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_extension_refuses_without_valid_seal(tmp_path, monkeypatch):
    mod = load("run_extension")
    monkeypatch.setattr(mod, "PKG", str(tmp_path))
    with pytest.raises(SystemExit, match="no seal"):
        mod.main("run-x")
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results/freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal check failed"):
        mod.main("run-x")


def test_extension_refuses_to_overwrite(tmp_path, monkeypatch):
    mod = load("run_extension")
    monkeypatch.setattr(mod, "PKG", str(tmp_path))
    (tmp_path / "results/run-x").mkdir(parents=True)
    (tmp_path / "results/freeze.json").write_text(json.dumps({"files": {}}))
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        mod.main("run-x")


def test_score_split_outputs_are_exclusive(tmp_path):
    src = open(os.path.join(PKG, "scripts/score_split.py")).read()
    assert src.count('"x")') == 2
