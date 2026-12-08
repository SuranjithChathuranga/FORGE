
from pathlib import Path

from forge.tools.glob import GlobTool


def test_finds_python_files(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text("print('hello')", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("notes", encoding="utf-8")

    tool = GlobTool(tmp_path)
    result = tool.execute({"pattern": "**/*.py"})

    assert result.success is True
    assert "main.py" in result.output
    assert "notes.txt" not in result.output


def test_finds_nested_files(tmp_path: Path) -> None:
    nested = tmp_path / "src" / "forge"
    nested.mkdir(parents=True)
    (nested / "agent.py").write_text("pass", encoding="utf-8")

    tool = GlobTool(tmp_path)
    result = tool.execute({"pattern": "**/*.py"})

    assert result.success is True
    assert "src/forge/agent.py" in result.output


def test_returns_empty_result_when_no_match(tmp_path: Path) -> None:
    tool = GlobTool(tmp_path)
    result = tool.execute({"pattern": "**/*.xyz"})

    assert result.success is True
    assert result.output == ""
    assert result.metadata["total_matches"] == 0


def test_rejects_absolute_pattern(tmp_path: Path) -> None:
    tool = GlobTool(tmp_path)
    result = tool.execute({"pattern": str(tmp_path / "*.py")})

    assert result.success is False
    assert "Absolute" in result.error


def test_rejects_parent_directory_traversal(tmp_path: Path) -> None:
    tool = GlobTool(tmp_path)
    result = tool.execute({"pattern": "../*.py"})

    assert result.success is False
    assert "traversal" in result.error


def test_respects_max_results(tmp_path: Path) -> None:
    for index in range(5):
        (tmp_path / f"file{index}.py").write_text(
            "pass",
            encoding="utf-8",
        )

    tool = GlobTool(tmp_path)
    result = tool.execute({
        "pattern": "*.py",
        "max_results": 2,
    })

    assert result.success is True
    assert result.metadata["total_matches"] == 5
    assert result.metadata["returned_matches"] == 2
    assert result.metadata["truncated"] is True


def test_returns_sorted_results(tmp_path: Path) -> None:
    for name in ["zebra.py", "apple.py", "mango.py"]:
        (tmp_path / name).write_text("pass", encoding="utf-8")

    tool = GlobTool(tmp_path)
    result = tool.execute({"pattern": "*.py"})

    assert result.success is True
    assert result.output.splitlines() == [
        "apple.py",
        "mango.py",
        "zebra.py",
    ]


def test_ignores_symlinks_outside_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    outside = tmp_path / "outside.py"
    outside.write_text("secret", encoding="utf-8")

    link = workspace / "external.py"

    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        # Symlink creation may be unavailable on some Windows setups.
        return

    tool = GlobTool(workspace)
    result = tool.execute({"pattern": "*.py"})

    assert result.success is True
    assert "external.py" not in result.output


def test_excludes_dependency_and_cache_directories(
    tmp_path: Path,
) -> None:
    (tmp_path / ".venv" / "Lib").mkdir(parents=True)

    (tmp_path / ".venv" / "Lib" / "hidden.py").write_text(
        "secret = True",
        encoding="utf-8",
    )

    (tmp_path / "__pycache__").mkdir()

    (tmp_path / "__pycache__" / "cached.pyc").write_text(
        "cache",
        encoding="utf-8",
    )

    (tmp_path / "src").mkdir()

    (tmp_path / "src" / "main.py").write_text(
        "print('hello')",
        encoding="utf-8",
    )

    tool = GlobTool(tmp_path)
    result = tool.execute({"pattern": "**/*"})

    assert result.success is True
    assert "src/main.py" in result.output
    assert ".venv" not in result.output
    assert "__pycache__" not in result.output
