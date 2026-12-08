
from pathlib import Path

from forge.tools.write import WriteTool


def test_creates_file_successfully(tmp_path: Path) -> None:
    tool = WriteTool(tmp_path)

    result = tool.execute(
        {
            "path": "example.py",
            "content": "print('Hello FORGE')\n",
        }
    )

    created_file = tmp_path / "example.py"

    assert result.success is True
    assert created_file.exists()
    assert created_file.read_text(encoding="utf-8") == (
        "print('Hello FORGE')\n"
    )


def test_creates_parent_directories(tmp_path: Path) -> None:
    tool = WriteTool(tmp_path)

    result = tool.execute(
        {
            "path": "src/example/main.py",
            "content": "print('Nested file')\n",
        }
    )

    created_file = tmp_path / "src" / "example" / "main.py"

    assert result.success is True
    assert created_file.exists()


def test_refuses_to_overwrite_existing_file(
    tmp_path: Path,
) -> None:
    existing_file = tmp_path / "example.txt"
    existing_file.write_text("Original content", encoding="utf-8")

    tool = WriteTool(tmp_path)

    result = tool.execute(
        {
            "path": "example.txt",
            "content": "Replacement content",
        }
    )

    assert result.success is False
    assert "already exists" in result.error
    assert existing_file.read_text(encoding="utf-8") == (
        "Original content"
    )


def test_rejects_absolute_paths(tmp_path: Path) -> None:
    tool = WriteTool(tmp_path)

    result = tool.execute(
        {
            "path": str(tmp_path / "outside.txt"),
            "content": "Not allowed",
        }
    )

    assert result.success is False
    assert "Absolute paths" in result.error


def test_rejects_paths_outside_workspace(
    tmp_path: Path,
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    tool = WriteTool(workspace)

    result = tool.execute(
        {
            "path": "../outside.txt",
            "content": "Not allowed",
        }
    )

    assert result.success is False
    assert "outside the workspace" in result.error


def test_rejects_content_over_one_mb(
    tmp_path: Path,
) -> None:
    tool = WriteTool(tmp_path)

    result = tool.execute(
        {
            "path": "large.txt",
            "content": "A" * 1_000_001,
        }
    )

    assert result.success is False
    assert "1 MB" in result.error
    assert not (tmp_path / "large.txt").exists()


def test_returns_file_metadata(tmp_path: Path) -> None:
    tool = WriteTool(tmp_path)

    result = tool.execute(
        {
            "path": "info.txt",
            "content": "Hello",
        }
    )

    assert result.success is True
    assert result.metadata["path"] == "info.txt"
    assert result.metadata["size_bytes"] == 5


def test_creates_empty_file(tmp_path: Path) -> None:
    tool = WriteTool(tmp_path)

    result = tool.execute(
        {
            "path": "empty.txt",
            "content": "",
        }
    )

    assert result.success is True
    assert (tmp_path / "empty.txt").read_text(
        encoding="utf-8"
    ) == ""
