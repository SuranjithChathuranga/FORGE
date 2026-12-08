
from pathlib import Path

from forge.tools.read import ReadTool


def test_reads_file_successfully(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text(
        "print('Hello')\nprint('FORGE')\n",
        encoding="utf-8",
    )

    tool = ReadTool(tmp_path)
    result = tool.execute({"path": "example.py"})

    assert result.success is True
    assert "1: print('Hello')" in result.output
    assert "2: print('FORGE')" in result.output


def test_reads_selected_line_range(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text(
        "line one\nline two\nline three\n",
        encoding="utf-8",
    )

    tool = ReadTool(tmp_path)
    result = tool.execute(
        {
            "path": "example.py",
            "start_line": 2,
            "end_line": 3,
        }
    )

    assert result.success is True
    assert "2: line two" in result.output
    assert "3: line three" in result.output
    assert "1: line one" not in result.output


def test_rejects_absolute_paths(tmp_path: Path) -> None:
    tool = ReadTool(tmp_path)

    result = tool.execute(
        {"path": str(tmp_path / "secret.txt")}
    )

    assert result.success is False
    assert "Absolute paths" in result.error


def test_rejects_paths_outside_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("Private content", encoding="utf-8")

    tool = ReadTool(workspace)

    result = tool.execute({"path": "../outside.txt"})

    assert result.success is False
    assert "outside the workspace" in result.error


def test_returns_error_for_missing_file(tmp_path: Path) -> None:
    tool = ReadTool(tmp_path)

    result = tool.execute({"path": "missing.txt"})

    assert result.success is False
    assert "File not found" in result.error


def test_rejects_invalid_line_range(tmp_path: Path) -> None:
    file_path = tmp_path / "example.txt"
    file_path.write_text("one\ntwo\n", encoding="utf-8")

    tool = ReadTool(tmp_path)

    result = tool.execute(
        {
            "path": "example.txt",
            "start_line": 2,
            "end_line": 1,
        }
    )

    assert result.success is False
    assert "end_line" in result.error


def test_returns_file_metadata(tmp_path: Path) -> None:
    file_path = tmp_path / "example.txt"
    file_path.write_text("Hello\nWorld\n", encoding="utf-8")

    tool = ReadTool(tmp_path)
    result = tool.execute({"path": "example.txt"})

    assert result.success is True
    assert result.metadata["total_lines"] == 2
    assert result.metadata["path"] == "example.txt"


def test_rejects_directory_instead_of_file(tmp_path: Path) -> None:
    directory = tmp_path / "folder"
    directory.mkdir()

    tool = ReadTool(tmp_path)
    result = tool.execute({"path": "folder"})

    assert result.success is False
    assert "not a regular file" in result.error
