
from pathlib import Path

from forge.tools.grep import GrepTool


def test_finds_matching_text_and_line_numbers(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text(
        "def main():\n    print('hello')\n",
        encoding="utf-8",
    )

    tool = GrepTool(tmp_path)
    result = tool.execute({"pattern": "print"})

    assert result.success is True
    assert "main.py:2:" in result.output
    assert "print('hello')" in result.output
    assert result.metadata["returned_matches"] == 1
    assert result.metadata["scanned_files"] == 1


def test_search_is_case_sensitive_by_default(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text(
        "Hello World\nhello world\n",
        encoding="utf-8",
    )

    tool = GrepTool(tmp_path)
    result = tool.execute({"pattern": "Hello"})

    assert result.success is True
    assert "main.py:1:" in result.output
    assert "main.py:2:" not in result.output


def test_supports_case_insensitive_search(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text(
        "Hello World\nhello world\n",
        encoding="utf-8",
    )

    tool = GrepTool(tmp_path)
    result = tool.execute({
        "pattern": "HELLO",
        "case_sensitive": False,
    })

    assert result.success is True
    assert "main.py:1:" in result.output
    assert "main.py:2:" in result.output
    assert result.metadata["returned_matches"] == 2


def test_respects_file_pattern(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text(
        "target text\n",
        encoding="utf-8",
    )
    (tmp_path / "notes.txt").write_text(
        "target text\n",
        encoding="utf-8",
    )

    tool = GrepTool(tmp_path)
    result = tool.execute({
        "pattern": "target",
        "file_pattern": "*.py",
    })

    assert result.success is True
    assert "main.py:1:" in result.output
    assert "notes.txt" not in result.output


def test_returns_empty_result_when_no_match(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text(
        "print('hello')\n",
        encoding="utf-8",
    )

    tool = GrepTool(tmp_path)
    result = tool.execute({"pattern": "missing_text"})

    assert result.success is True
    assert result.output == ""
    assert result.metadata["returned_matches"] == 0
    assert result.metadata["truncated"] is False


def test_rejects_absolute_file_pattern(tmp_path: Path) -> None:
    tool = GrepTool(tmp_path)

    result = tool.execute({
        "pattern": "hello",
        "file_pattern": str(tmp_path / "*.py"),
    })

    assert result.success is False
    assert "Invalid file pattern" in result.error


def test_rejects_parent_directory_traversal(tmp_path: Path) -> None:
    tool = GrepTool(tmp_path)

    result = tool.execute({
        "pattern": "hello",
        "file_pattern": "../*.py",
    })

    assert result.success is False
    assert "Invalid file pattern" in result.error


def test_respects_max_results(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text(
        "match one\nmatch two\nmatch three\n",
        encoding="utf-8",
    )

    tool = GrepTool(tmp_path)
    result = tool.execute({
        "pattern": "match",
        "max_results": 2,
    })

    assert result.success is True
    assert len(result.output.splitlines()) == 2
    assert result.metadata["returned_matches"] == 2
    assert result.metadata["truncated"] is True


def test_excludes_dependency_and_cache_directories(
    tmp_path: Path,
) -> None:
    (tmp_path / ".venv" / "Lib").mkdir(parents=True)
    (tmp_path / ".venv" / "Lib" / "hidden.py").write_text(
        "target_secret = True\n",
        encoding="utf-8",
    )

    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "cached.py").write_text(
        "target_cache = True\n",
        encoding="utf-8",
    )

    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text(
        "target_visible = True\n",
        encoding="utf-8",
    )

    tool = GrepTool(tmp_path)
    result = tool.execute({"pattern": "target"})

    assert result.success is True
    assert "src/main.py:1:" in result.output
    assert ".venv" not in result.output
    assert "__pycache__" not in result.output


def test_ignores_symlinks_outside_workspace(
    tmp_path: Path,
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    outside = tmp_path / "outside.py"
    outside.write_text(
        "secret_target = True\n",
        encoding="utf-8",
    )

    link = workspace / "external.py"

    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        # Symlink creation may be unavailable on some Windows setups.
        return

    tool = GrepTool(workspace)
    result = tool.execute({"pattern": "secret_target"})

    assert result.success is True
    assert "external.py" not in result.output
    assert result.metadata["returned_matches"] == 0
