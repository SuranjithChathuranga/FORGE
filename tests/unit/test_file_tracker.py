
from pathlib import Path

from forge.tools.file_tracker import FileSnapshotTracker


def test_records_file_read(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("print('hello')", encoding="utf-8")

    tracker = FileSnapshotTracker(tmp_path)

    content_hash = tracker.record_read("example.py")

    assert len(content_hash) == 64
    assert tracker.has_been_read("example.py")


def test_verifies_unchanged_file(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("original content", encoding="utf-8")

    tracker = FileSnapshotTracker(tmp_path)
    tracker.record_read("example.py")

    assert tracker.verify_unchanged("example.py") is True


def test_detects_modified_file(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("original content", encoding="utf-8")

    tracker = FileSnapshotTracker(tmp_path)
    tracker.record_read("example.py")

    file_path.write_text("modified content", encoding="utf-8")

    assert tracker.verify_unchanged("example.py") is False


def test_rejects_file_not_read_in_session(
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("content", encoding="utf-8")

    tracker = FileSnapshotTracker(tmp_path)

    assert tracker.verify_unchanged("example.py") is False


def test_rejects_path_outside_workspace(
    tmp_path: Path,
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    outside_file = tmp_path / "outside.py"
    outside_file.write_text("content", encoding="utf-8")

    tracker = FileSnapshotTracker(workspace)

    try:
        tracker.record_read("../outside.py")
        assert False, "Outside paths must be rejected."
    except ValueError:
        pass


def test_detects_deleted_file(tmp_path: Path) -> None:
    file_path = tmp_path / "example.py"
    file_path.write_text("content", encoding="utf-8")

    tracker = FileSnapshotTracker(tmp_path)
    tracker.record_read("example.py")

    file_path.unlink()

    try:
        tracker.verify_unchanged("example.py")
        assert False, "Deleted files must not verify."
    except FileNotFoundError:
        pass
