from datetime import datetime
from pathlib import Path
from typing import List, Optional
from ctx_tool.config import find_ctx_root, get_ctx_dir


def get_progress_file(root: Optional[Path] = None) -> Path:
    """Get path to .ctx/progress.md."""
    ctx_dir = get_ctx_dir(root)
    return ctx_dir / "progress.md"


def log_entry(message: str, root: Optional[Path] = None) -> bool:
    """Append a timestamped log entry to progress.md."""
    progress_file = get_progress_file(root)
    if not progress_file.parent.exists():
        return False

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"- **[{timestamp}]** {message}\n"

    try:
        if not progress_file.exists():
            with open(progress_file, "w", encoding="utf-8") as f:
                f.write("# Session Progress Log\n\n")

        with open(progress_file, "a", encoding="utf-8") as f:
            f.write(entry)
        return True
    except Exception:
        return False


def get_entries(root: Optional[Path] = None) -> List[str]:
    """Read all log entries from progress.md."""
    progress_file = get_progress_file(root)
    if not progress_file.exists():
        return []

    try:
        lines = progress_file.read_text(encoding="utf-8").splitlines()
        entries = [line.strip() for line in lines if line.strip().startswith("- **[")]
        return entries
    except Exception:
        return []


def reset_session(root: Optional[Path] = None) -> bool:
    """Reset progress.md to clean state."""
    progress_file = get_progress_file(root)
    if not progress_file.parent.exists():
        return False

    try:
        with open(progress_file, "w", encoding="utf-8") as f:
            f.write("# Session Progress Log\n\n")
        return True
    except Exception:
        return False
