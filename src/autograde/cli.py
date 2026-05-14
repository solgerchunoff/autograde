import argparse
import subprocess
import sys


def run_git_command(args, **kwargs):
    return subprocess.run(
        ["git"] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        **kwargs,
    )


def is_git_repository(repository_url: str) -> bool:
    result = run_git_command(["ls-remote", repository_url])
    return result.returncode == 0


def has_remote_branch(repository_url: str, branch: str) -> bool:
    result = run_git_command(["ls-remote", "--heads", repository_url, branch])
    return bool(result.stdout.strip())


def file_exists_in_branch(repository_url: str, branch: str, file_path: str) -> bool:
    """Check if a file exists in a specific branch of a remote repository."""
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir) / "repo"

        # Clone the repository
        result = subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", branch, repository_url, str(tmp_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )

        if result.returncode != 0:
            # If branch-specific clone fails, try cloning default branch and checking out
            result = subprocess.run(
                ["git", "clone", "--depth", "1", repository_url, str(tmp_path)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                text=True,
            )
            if result.returncode != 0:
                return False

            # Checkout the specific branch
            result = subprocess.run(
                ["git", "checkout", branch],
                cwd=tmp_path,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                text=True,
            )
            if result.returncode != 0:
                return False

        # Check if file exists
        return (tmp_path / file_path).exists()


def check_repository(repository_url: str) -> dict[str, bool]:
    results = {
        "is_git_repository": False,
        "has_main_branch": False,
        "has_feature_branch": False,
        "file1_exists_in_main": False,
    }

    if not is_git_repository(repository_url):
        return results

    results["is_git_repository"] = True
    results["has_main_branch"] = has_remote_branch(repository_url, "main")
    results["has_feature_branch"] = has_remote_branch(repository_url, "feature")

    if results["has_main_branch"]:
        results["file1_exists_in_main"] = file_exists_in_branch(
            repository_url, "main", "file1.txt"
        )

    return results


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate that a Git repository contains required branches and files."
    )
    parser.add_argument("repository_url", help="Repository URL to validate")
    args = parser.parse_args()

    results = check_repository(args.repository_url)
    valid = all(results.values())

    print("Repository validation results:")
    print(f"- Git repository: {results['is_git_repository']}")
    print(f"- main branch: {results['has_main_branch']}")
    print(f"- feature branch: {results['has_feature_branch']}")
    print(f"- file1.txt in main: {results['file1_exists_in_main']}")

    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
