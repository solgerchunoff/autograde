import subprocess
import tempfile
from pathlib import Path

from src.autograde.cli import check_repository


def init_git_repository(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "init", "-b", "main"],
        cwd=path,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )


def run_git(path: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=path,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )


def create_commit(path: Path, file_name: str, content: str, message: str) -> None:
    file_path = path / file_name
    file_path.write_text(content, encoding="utf-8")
    run_git(path, "add", file_name)
    run_git(path, "commit", "-m", message)


def test_check_repository_valid_repo(tmp_path: Path):
    init_git_repository(tmp_path)
    create_commit(tmp_path, "file1.txt", "hello", "Add file1.txt")
    run_git(tmp_path, "checkout", "-b", "feature")
    run_git(tmp_path, "checkout", "main")

    results = check_repository(str(tmp_path))

    assert results["is_git_repository"]
    assert results["has_main_branch"]
    assert results["has_feature_branch"]
    assert results["file1_exists_in_main"]


def test_check_repository_missing_feature_branch(tmp_path: Path):
    init_git_repository(tmp_path)
    create_commit(tmp_path, "file1.txt", "hello", "Add file1.txt")

    results = check_repository(str(tmp_path))

    assert results["is_git_repository"]
    assert results["has_main_branch"]
    assert not results["has_feature_branch"]
    assert results["file1_exists_in_main"]


def test_check_repository_missing_file1(tmp_path: Path):
    init_git_repository(tmp_path)
    run_git(tmp_path, "commit", "--allow-empty", "-m", "Initial commit")
    run_git(tmp_path, "checkout", "-b", "feature")
    run_git(tmp_path, "checkout", "main")

    results = check_repository(str(tmp_path))

    assert results["is_git_repository"]
    assert results["has_main_branch"]
    assert results["has_feature_branch"]
    assert not results["file1_exists_in_main"]
