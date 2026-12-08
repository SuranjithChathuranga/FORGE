
"""Repository discovery and metadata for FORGE."""

from dataclasses import dataclass
from pathlib import Path

from git import InvalidGitRepositoryError, NoSuchPathError, Repo


@dataclass(frozen=True)
class RepositoryContext:
    """Information about the repository FORGE is working in."""

    root: Path
    is_git_repository: bool
    branch: str | None = None
    commit: str | None = None

    @property
    def name(self) -> str:
        return self.root.name

    @property
    def display_type(self) -> str:
        return "Git repository" if self.is_git_repository else "Directory"


def discover_repository(
    start_path: str | Path | None = None,
) -> RepositoryContext:
    """Discover the Git repository containing start_path.

    If no Git repository is found, use the supplied directory.
    The function does not modify files or execute shell commands.
    """

    start = Path(start_path or Path.cwd()).expanduser().resolve()

    if not start.exists():
        raise FileNotFoundError(f"Path does not exist: {start}")

    if start.is_file():
        start = start.parent

    try:
        repo = Repo(start, search_parent_directories=True)

        working_tree = repo.working_tree_dir
        if working_tree is None:
            raise InvalidGitRepositoryError(
                "Git repository has no working tree."
            )

        root = Path(working_tree).resolve()

        branch = None
        try:
            if not repo.head.is_detached:
                branch = repo.active_branch.name
        except (TypeError, ValueError):
            branch = None

        commit = None
        try:
            commit = repo.head.commit.hexsha
        except (ValueError, TypeError):
            # The repository may have no commits yet.
            commit = None

        return RepositoryContext(
            root=root,
            is_git_repository=True,
            branch=branch,
            commit=commit,
        )

    except (InvalidGitRepositoryError, NoSuchPathError):
        return RepositoryContext(
            root=start,
            is_git_repository=False,
        )
