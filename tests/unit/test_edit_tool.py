
from pathlib import Path

from forge.tools.edit import EditTool
from forge.tools.file_tracker import FileSnapshotTracker
from forge.tools.read import ReadTool


def create_edit_tool(
    workspace: Path,
    file_path: str,
) -> EditTool:
    """Create a tracker, read a file and return its Edit Tool."""

    tracker = FileSnapshotTracker(workspace)
    read_tool = ReadTool(workspace, tracker)

    read_result = read_tool.execute({"path": file_path})

    assert read_result.success is True

    return EditTool(workspace, tracker)


def test_replaces_unique_string(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("print('old')", encoding="utf-8")

    tool = create_edit_tool(tmp_path, "example.py")

    result = tool.execute({
        "path": "example.py",
        "old_string": "old",
        "new_string": "new",
    })

    assert result.success is True
    assert file_path.read_text(encoding="utf-8") == "print('new')"


def test_rejects_file_not_read(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("original", encoding="utf-8")

    tracker = FileSnapshotTracker(tmp_path)
    tool = EditTool(tmp_path, tracker)

    result = tool.execute({
        "path": "example.py",
        "old_string": "original",
        "new_string": "updated",
    })

    assert result.success is False
    assert "read before" in result.error


def test_rejects_modified_file(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("original", encoding="utf-8")

    tool = create_edit_tool(tmp_path, "example.py")

    file_path.write_text("external change", encoding="utf-8")

    result = tool.execute({
        "path": "example.py",
        "old_string": "external",
        "new_string": "updated",
    })

    assert result.success is False
    assert "changed since it was read" in result.error


def test_rejects_missing_target(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("original", encoding="utf-8")

    tool = create_edit_tool(tmp_path, "example.py")

    result = tool.execute({
        "path": "example.py",
        "old_string": "missing",
        "new_string": "updated",
    })

    assert result.success is False
    assert "not found" in result.error
    assert file_path.read_text(encoding="utf-8") == "original"


def test_rejects_multiple_matches(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("hello hello", encoding="utf-8")

    tool = create_edit_tool(tmp_path, "example.py")

    result = tool.execute({
        "path": "example.py",
        "old_string": "hello",
        "new_string": "goodbye",
    })

    assert result.success is False
    assert "ambiguous" in result.error
    assert file_path.read_text(encoding="utf-8") == "hello hello"


def test_rejects_absolute_path(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("original", encoding="utf-8")

    tool = create_edit_tool(tmp_path, "example.py")

    result = tool.execute({
        "path": str(file_path),
        "old_string": "original",
        "new_string": "updated",
    })

    assert result.success is False
    assert "Absolute paths" in result.error


def test_updates_snapshot_after_successful_edit(
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("old value", encoding="utf-8")

    tool = create_edit_tool(tmp_path, "example.py")

    first_result = tool.execute({
        "path": "example.py",
        "old_string": "old",
        "new_string": "new",
    })

    second_result = tool.execute({
        "path": "example.py",
        "old_string": "value",
        "new_string": "content",
    })

    assert first_result.success is True
    assert second_result.success is True
    assert file_path.read_text(encoding="utf-8") == "new content"


def test_rejects_different_workspace_tracker(
    tmp_path: Path,
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    other_workspace = tmp_path / "other"
    other_workspace.mkdir()

    tracker = FileSnapshotTracker(other_workspace)

    try:
        EditTool(workspace, tracker)
        assert False, "Different workspaces must be rejected."
    except ValueError:
        pass
