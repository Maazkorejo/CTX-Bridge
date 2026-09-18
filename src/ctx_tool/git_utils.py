import fnmatch
from pathlib import Path
from typing import Any, Dict, List, Optional
import git

SENSITIVE_PATTERNS = [
    "*.env*",
    "*.pem",
    "*.key",
    "id_rsa*",
    "id_ed25519*",
    "*credentials*.json",
    "*secret*",
]


def is_sensitive_file(filename: str) -> bool:
    """Check if file matches sensitive pattern list."""
    name = Path(filename).name.lower()
    return any(fnmatch.fnmatch(name, pat.lower()) for pat in SENSITIVE_PATTERNS)


def get_repo(path: Optional[Path] = None) -> Optional[git.Repo]:
    """Get GitPython Repo object or None if not a git repo."""
    try:
        start_path = path or Path.cwd()
        return git.Repo(start_path, search_parent_directories=True)
    except (git.InvalidGitRepositoryError, git.NoSuchPathError):
        return None


def is_git_repo(path: Optional[Path] = None) -> bool:
    """Check if given path is inside a git repository."""
    return get_repo(path) is not None


def get_branch(repo: Optional[git.Repo]) -> str:
    """Get active branch name or 'HEAD detached'."""
    if not repo:
        return "N/A (Not a git repository)"
    try:
        return repo.active_branch.name
    except TypeError:
        return "HEAD (detached)"
    except Exception:
        return "unknown"


def get_git_status(repo: Optional[git.Repo]) -> Dict[str, List[str]]:
    """Return dictionary of staged, unstaged, untracked, and deleted files."""
    if not repo:
        return {"staged": [], "unstaged": [], "untracked": [], "deleted": []}

    staged = []
    unstaged = []
    deleted = []

    try:
        # Diff between HEAD and index (staged)
        if repo.head.is_valid():
            staged_diffs = repo.index.diff(repo.head.commit)
            staged = [d.a_path for d in staged_diffs if d.a_path]
        else:
            staged_diffs = repo.index.diff(git.NULL_TREE)
            staged = [d.a_path for d in staged_diffs if d.a_path]

        # Diff between index and working tree (unstaged)
        unstaged_diffs = repo.index.diff(None)
        for d in unstaged_diffs:
            if d.deleted_file and d.a_path:
                deleted.append(d.a_path)
            elif d.a_path:
                unstaged.append(d.a_path)
        untracked = list(repo.untracked_files or [])
    except Exception:
        pass

    return {
        "staged": [f for f in set(staged) if not is_sensitive_file(f)],
        "unstaged": [f for f in set(unstaged) if not is_sensitive_file(f)],
        "untracked": [f for f in untracked if not is_sensitive_file(f)],
        "deleted": [f for f in set(deleted) if not is_sensitive_file(f)],
    }


def get_git_diff(repo: Optional[git.Repo], max_lines: int = 300) -> str:
    """Get working tree git diff (staged + unstaged), truncated if larger than max_lines."""
    if not repo:
        return ""

    diff_text = ""
    exclude_args = ["--", "."] + [f":(exclude){pat}" for pat in SENSITIVE_PATTERNS]

    try:
        # Unstaged diff excluding sensitive files
        unstaged_diff = repo.git.diff(*exclude_args)
        diff_text += unstaged_diff

        # Staged diff excluding sensitive files
        if repo.head.is_valid():
            staged_diff = repo.git.diff("--cached", *exclude_args)
            if staged_diff:
                if diff_text:
                    diff_text += "\n\n# --- Staged Changes ---\n\n"
                diff_text += staged_diff
    except Exception:
        try:
            diff_text += repo.git.diff()
        except Exception:
            return ""

    if not diff_text.strip():
        return "No uncommitted code changes detected."

    lines = diff_text.splitlines()
    if len(lines) > max_lines:
        truncated_lines = lines[:max_lines]
        truncated_lines.append(
            f"\n... [Diff truncated: {len(lines) - max_lines} more lines omitted for length. Use `git diff` for full diff]"
        )
        return "\n".join(truncated_lines)

    return diff_text


def get_recent_commits(repo: Optional[git.Repo], limit: int = 5) -> List[Dict[str, str]]:
    """Return list of recent commit dictionaries."""
    if not repo:
        return []

    commits = []
    try:
        if not repo.head.is_valid():
            return []
        for commit in repo.iter_commits(max_count=limit):
            commits.append(
                {
                    "hexsha": commit.hexsha[:7],
                    "message": commit.message.split("\n")[0],
                    "author": str(commit.author),
                    "committed_date": str(commit.committed_datetime),
                }
            )
    except Exception:
        pass

    return commits
