import json
from pathlib import Path
from ctx_tool.detector import detect_project_type


def test_detect_python_project(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "test"\n', encoding="utf-8")
    proj_type, meta = detect_project_type(tmp_path)
    assert proj_type == "Python"
    assert meta["language"] == "Python"


def test_detect_node_project(tmp_path: Path):
    pkg = {"name": "node-app", "dependencies": {"express": "^4.18.0"}}
    (tmp_path / "package.json").write_text(json.dumps(pkg), encoding="utf-8")
    proj_type, meta = detect_project_type(tmp_path)
    assert proj_type in ["JavaScript", "TypeScript"]
    assert meta["framework"] == "Express"
    assert "express" in meta["key_dependencies"]


def test_detect_rust_project(tmp_path: Path):
    (tmp_path / "Cargo.toml").write_text('[package]\nname = "rust-app"\n', encoding="utf-8")
    proj_type, _ = detect_project_type(tmp_path)
    assert proj_type == "Rust"
