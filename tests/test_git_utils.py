from pathlib import Path
import git
from ctx_tool.git_utils import get_branch, get_git_status, get_repo, is_git_repo


def test_git_utils_non_repo(tmp_path: Path):
    repo = get_repo(tmp_path)
    assert repo is None
    assert is_git_repo(tmp_path) is False
    assert get_branch(repo) == "N/A (Not a git repository)"


def test_git_utils_real_repo(tmp_path: Path):
    repo = git.Repo.init(tmp_path)
    assert is_git_repo(tmp_path) is True

    # Create file
    test_file = tmp_path / "hello.txt"
    test_file.write_text("hello world", encoding="utf-8")

    status = get_git_status(repo)
    assert "hello.txt" in status["untracked"]

    # Stage file
    repo.index.add(["hello.txt"])
    status_staged = get_git_status(repo)
    assert "hello.txt" in status_staged["staged"]
