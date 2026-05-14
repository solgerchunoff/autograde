# autograde

`autograde` is a small CLI tool that checks whether a Git repository URL meets the following conditions:

- The repository is a Git repository.
- The repository has a `main` branch.
- The repository has a `feature` branch in the remote.
- The file `file1.txt` exists in the `main` branch.

## Usage

```bash
autograde <repository-url>
```

The command exits with code `0` when the repository meets all requirements, otherwise it exits with code `1`.
