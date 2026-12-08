
from pathlib import Path

from git import Repo

from forge.memory.repository import discover_repository


def test_discovers_non_git_directory(tmp_path: Path) -> None:
    context = discover_repository(tmp_path)

    assert context.root == tmp_path.resolve()
    assert context.is_git_repository is False
    assert context.branch is None
    assert context.commit is None


def test_discovers_git_repository(tmp_path: Path) -> None:
    Repo.init(tmp_path)

    context = discover_repository(tmp_path)

    assert context.root == tmp_path.resolve()
    assert context.is_git_repository is True


def test_discovers_parent_git_repository(tmp_path: Path) -> None:
    Repo.init(tmp_path)

    nested_directory = tmp_path / "src" / "example"
    nested_directory.mkdir(parents=True)

    context = discover_repository(nested_directory)

    assert context.root == tmp_path.resolve()
    assert context.is_git_repository is True


def test_discovers_repository_from_file(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("print('hello')", encoding="utf-8")

    context = discover_repository(file_path)

    assert context.root == tmp_path.resolve()
    assert context.is_git_repository is False
