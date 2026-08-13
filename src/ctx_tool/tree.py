from pathlib import Path
from typing import List, Optional, Set
import pathspec


def load_gitignore(root: Path) -> Optional[pathspec.PathSpec]:
    """Load .gitignore file as pathspec matcher."""
    gitignore_file = root / ".gitignore"
    if gitignore_file.exists():
        try:
            patterns = gitignore_file.read_text(encoding="utf-8").splitlines()
            return pathspec.PathSpec.from_lines("gitignore", patterns)
        except Exception:
            pass
    return None


def generate_tree(
    root_path: Optional[Path] = None,
    max_depth: int = 4,
    ignore_patterns: Optional[List[str]] = None,
    modified_files: Optional[Set[str]] = None,
) -> str:
    """Generate ASCII directory tree representation."""
    root = (root_path or Path.cwd()).resolve()
    spec = load_gitignore(root)
    custom_ignores = set(ignore_patterns or [".git", "__pycache__", ".venv", "venv", "node_modules", ".ctx"])
    modified = modified_files or set()

    lines = [f"{root.name}/"]

    def _walk(directory: Path, prefix: str = "", depth: int = 1):
        if depth > max_depth:
            return

        try:
            entries = sorted(list(directory.iterdir()), key=lambda x: (not x.is_dir(), x.name.lower()))
        except PermissionError:
            return

        filtered_entries = []
        for entry in entries:
            name = entry.name
            if name in custom_ignores:
                continue

            rel_path_str = str(entry.relative_to(root)).replace("\\", "/")
            if spec and spec.match_file(rel_path_str):
                continue

            filtered_entries.append(entry)

        count = len(filtered_entries)
        for i, entry in enumerate(filtered_entries):
            is_last = i == (count - 1)
            connector = "└── " if is_last else "├── "
            rel_path_str = str(entry.relative_to(root)).replace("\\", "/")

            mod_marker = " *" if rel_path_str in modified else ""

            if entry.is_dir() and not entry.is_symlink():
                lines.append(f"{prefix}{connector}{entry.name}/{mod_marker}")
                new_prefix = prefix + ("    " if is_last else "│   ")
                _walk(entry, new_prefix, depth + 1)
            elif entry.is_dir() and entry.is_symlink():
                lines.append(f"{prefix}{connector}{entry.name}/ (symlink){mod_marker}")
            else:
                lines.append(f"{prefix}{connector}{entry.name}{mod_marker}")

    _walk(root)
    return "\n".join(lines)
