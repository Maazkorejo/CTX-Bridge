import json
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

CTX_DIR_NAME = ".ctx"
CONFIG_FILE_NAME = "config.json"
EXPORTS_DIR_NAME = "exports"


def find_ctx_root(start_path: Optional[Path] = None) -> Optional[Path]:
    """Find the root directory containing .ctx by searching upward."""
    curr = (start_path or Path.cwd()).resolve()
    for parent in [curr] + list(curr.parents):
        if (parent / CTX_DIR_NAME).is_dir():
            return parent
    return None


def get_ctx_dir(root: Optional[Path] = None) -> Path:
    """Return .ctx directory path for given root or current working dir."""
    base = root or find_ctx_root() or Path.cwd()
    return base / CTX_DIR_NAME


def is_initialized(root: Optional[Path] = None) -> bool:
    """Check if .ctx directory exists in current project."""
    return get_ctx_dir(root).exists()


def init_ctx_dir(project_name: str, project_type: str, root: Optional[Path] = None) -> Tuple[Path, Dict[str, Any]]:
    """Initialize .ctx directory and default config."""
    base = root or Path.cwd()
    ctx_dir = base / CTX_DIR_NAME
    ctx_dir.mkdir(exist_ok=True)

    exports_dir = ctx_dir / EXPORTS_DIR_NAME
    exports_dir.mkdir(exist_ok=True)

    config_path = ctx_dir / CONFIG_FILE_NAME
    default_config: Dict[str, Any] = {
        "project_name": project_name,
        "project_type": project_type,
        "template": "generic",
        "export_format": "markdown",
        "max_diff_lines": 300,
        "max_tree_depth": 4,
        "ignore_patterns": ["node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build", ".ctx"],
    }

    if not config_path.exists():
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(default_config, f, indent=2)

    progress_path = ctx_dir / "progress.md"
    if not progress_path.exists():
        with open(progress_path, "w", encoding="utf-8") as f:
            f.write("# Session Progress Log\n\n")

    # Auto-add .ctx/ to .gitignore to prevent accidental commit of sensitive snapshots
    gitignore_path = base / ".gitignore"
    try:
        if gitignore_path.exists():
            content = gitignore_path.read_text(encoding="utf-8")
            if ".ctx" not in content and ".ctx/" not in content:
                with open(gitignore_path, "a", encoding="utf-8") as f:
                    if not content.endswith("\n"):
                        f.write("\n")
                    f.write("\n# AI Context Handoff snapshot directory\n.ctx/\n")
        else:
            with open(gitignore_path, "w", encoding="utf-8") as f:
                f.write("# AI Context Handoff snapshot directory\n.ctx/\n")
    except Exception:
        pass

    return ctx_dir, default_config


def load_config(root: Optional[Path] = None) -> Dict[str, Any]:
    """Load config from .ctx/config.json."""
    ctx_dir = get_ctx_dir(root)
    config_path = ctx_dir / CONFIG_FILE_NAME
    if not config_path.exists():
        return {}
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(config: Dict[str, Any], root: Optional[Path] = None) -> bool:
    """Save config dictionary to .ctx/config.json."""
    ctx_dir = get_ctx_dir(root)
    if not ctx_dir.exists():
        return False
    config_path = ctx_dir / CONFIG_FILE_NAME
    try:
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
        return True
    except Exception:
        return False
