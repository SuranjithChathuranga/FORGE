
"""Session-based file snapshot tracking for FORGE."""

import hashlib
from pathlib import Path


class FileSnapshotTracker:
    """Track file contents read during the current FORGE session."""

    def __init__(self, workspace_root: str | Path) -> None:
        self.workspace_root = Path(workspace_root).resolve()

        if not self.workspace_root.is_dir():
            raise NotADirectoryError(
                f"Workspace directory does not exist: "
                f"{self.workspace_root}"
            )

        self._snapshots: dict[str, str] = {}

    def _resolve_path(self, path: str) -> Path:
        """Resolve a file path and enforce workspace boundaries."""

        requested_path = Path(path)

        if requested_path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")

        resolved_path = (
            self.workspace_root / requested_path
        ).resolve(strict=True)

        try:
            resolved_path.relative_to(self.workspace_root)
        except ValueError as exc:
            raise ValueError(
                "Access denied: path is outside the workspace."
            ) from exc

        if not resolved_path.is_file():
            raise ValueError("The requested path is not a regular file.")

        return resolved_path

    def record_read(self, path: str) -> str:
        """Record the SHA-256 hash of a file read in this session."""

        file_path = self._resolve_path(path)
        content = file_path.read_bytes()

        content_hash = hashlib.sha256(content).hexdigest()

        relative_path = str(
            file_path.relative_to(self.workspace_root)
        )

        self._snapshots[relative_path] = content_hash

        return content_hash

    def verify_unchanged(self, path: str) -> bool:
        """Check whether a file matches its recorded snapshot."""

        file_path = self._resolve_path(path)

        relative_path = str(
            file_path.relative_to(self.workspace_root)
        )

        recorded_hash = self._snapshots.get(relative_path)

        if recorded_hash is None:
            return False

        current_content = file_path.read_bytes()
        current_hash = hashlib.sha256(current_content).hexdigest()

        return current_hash == recorded_hash

    def has_been_read(self, path: str) -> bool:
        """Check whether a file has been read in this session."""

        try:
            file_path = self._resolve_path(path)
        except (ValueError, OSError):
            return False

        relative_path = str(
            file_path.relative_to(self.workspace_root)
        )

        return relative_path in self._snapshots
