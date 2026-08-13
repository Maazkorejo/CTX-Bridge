from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
import pyperclip

from ctx_tool.config import find_ctx_root, get_ctx_dir, load_config
from ctx_tool.detector import detect_project_type
from ctx_tool.git_utils import get_branch, get_git_diff, get_git_status, get_recent_commits, get_repo
from ctx_tool.session import get_entries
from ctx_tool.templates import get_template_preamble
from ctx_tool.tree import generate_tree


def export_context(
    template_name: str = "generic",
    root_path: Optional[Path] = None,
    save_to_file: bool = True,
    copy_to_clipboard: bool = True,
) -> Tuple[str, Optional[Path], bool]:
    """Generate handoff markdown snapshot, optionally save file and copy to clipboard.

    Returns:
        (markdown_text, output_file_path, clipboard_success_boolean)
    """
    root = find_ctx_root(root_path) or Path.cwd()
    config = load_config(root)

    proj_name = config.get("project_name", root.name)
    proj_type, meta = detect_project_type(root)
    template_key = template_name or config.get("template", "generic")

    repo = get_repo(root)
    branch = get_branch(repo)
    commits = get_recent_commits(repo, limit=5)
    git_status = get_git_status(repo)
    diff_text = get_git_diff(repo, max_lines=config.get("max_diff_lines", 300))

    modified_files = set(git_status["staged"] + git_status["unstaged"])
    tree_text = generate_tree(
        root_path=root,
        max_depth=config.get("max_tree_depth", 4),
        ignore_patterns=config.get("ignore_patterns", None),
        modified_files=modified_files,
    )

    log_entries = get_entries(root)
    preamble = get_template_preamble(template_key)

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Build Markdown
    parts = []
    parts.append(f"# 🔄 Context Handoff — {proj_name}\n")
    parts.append(f"> **Generated at**: {now_str}\n")
    parts.append(f"> {preamble}\n")

    # Session Progress
    parts.append("## 📋 Session Progress Log")
    if log_entries:
        for entry in log_entries:
            parts.append(entry)
    else:
        parts.append("*No progress entries recorded for this session yet. (Use `ctx log \"...\"` to add notes)*")
    parts.append("")

    # Git State
    parts.append("## 🌿 Git State")
    parts.append(f"- **Branch**: `{branch}`")
    if git_status["staged"]:
        parts.append(f"- **Staged Files**: {', '.join(f'`{f}`' for f in git_status['staged'][:5])}")
    if git_status["unstaged"]:
        parts.append(f"- **Unstaged Files**: {', '.join(f'`{f}`' for f in git_status['unstaged'][:5])}")
    if git_status["untracked"]:
        parts.append(f"- **Untracked Files**: {', '.join(f'`{f}`' for f in git_status['untracked'][:5])}")

    if commits:
        parts.append("\n**Recent Commits**:")
        for c in commits:
            parts.append(f"- `{c['hexsha']}` — {c['message']}")
    parts.append("")

    # Git Diff
    parts.append("## 📝 Code Changes (git diff)")
    parts.append("```diff")
    parts.append(diff_text)
    parts.append("```\n")

    # File Tree
    parts.append("## 📁 Project Structure (`*` = modified)")
    parts.append("```")
    parts.append(tree_text)
    parts.append("```\n")

    # Metadata
    parts.append("## 🔧 Project Info")
    parts.append(f"- **Type**: {proj_type}")
    if meta.get("framework") != "Generic":
        parts.append(f"- **Framework**: {meta.get('framework')}")
    if meta.get("key_dependencies"):
        parts.append(f"- **Key Dependencies**: {', '.join(meta['key_dependencies'][:8])}")

    markdown_content = "\n".join(parts)

    # Save to file
    out_file = None
    if save_to_file:
        ctx_dir = get_ctx_dir(root)
        exports_dir = ctx_dir / "exports"
        exports_dir.mkdir(exist_ok=True)
        filename = f"handoff_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        out_file = exports_dir / filename
        try:
            out_file.write_text(markdown_content, encoding="utf-8")
        except Exception:
            out_file = None

    # Copy to clipboard
    clipboard_ok = False
    if copy_to_clipboard:
        try:
            pyperclip.copy(markdown_content)
            clipboard_ok = True
        except Exception:
            clipboard_ok = False

    return markdown_content, out_file, clipboard_ok


def export_chat_context(
    goal: str = "",
    code_or_context: str = "",
    next_task: str = "",
    template_name: str = "generic",
    copy_to_clipboard: bool = True,
) -> Tuple[str, bool]:
    """Generate web chat handoff prompt, formatted for AI assistants.

    Returns:
        (markdown_text, clipboard_success_boolean)
    """
    preamble = get_template_preamble(template_name)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    parts = []
    parts.append("# 🌐 Web Chat Session Handoff\n")
    parts.append(f"> **Generated at**: {now_str}\n")
    parts.append(f"> {preamble}\n")

    if goal.strip():
        parts.append("## 🎯 Project / Task Goal")
        parts.append(goal.strip())
        parts.append("")

    if code_or_context.strip():
        parts.append("## 💻 Context & Code Snapshot")
        parts.append("```")
        parts.append(code_or_context.strip())
        parts.append("```\n")

    if next_task.strip():
        parts.append("## 📍 Next Task / Where We Left Off")
        parts.append(next_task.strip())
        parts.append("")

    markdown_content = "\n".join(parts)

    clipboard_ok = False
    if copy_to_clipboard:
        try:
            pyperclip.copy(markdown_content)
            clipboard_ok = True
        except Exception:
            clipboard_ok = False

    return markdown_content, clipboard_ok

