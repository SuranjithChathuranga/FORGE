
"""Safe exact-string editing tool for FORGE."""

import os
import tempfile
from pathlib import Path

from pydantic import BaseModel, Field

from forge.tools.base import BaseTool, ToolResult
from forge.tools.file_tracker import FileSnapshotTracker


class EditArguments(BaseModel):
    """Arguments accepted by the Edit tool."""

    path: str = Field(
        min_length=1,
        description="Existing file path relative to the workspace root.",
    )
    old_string: str = Field(
        min_length=1,
        description="Exact text to locate in the file.",
    )
    new_string: str = Field(
        description="Replacement text.",
    )


class EditTool(BaseTool):
    """Edit files using exact-string replacement and snapshot checks."""

    name = "edit"
    description = (
        "Replace one unique exact string in a file inside the workspace. "
        "The file must have been read and must remain unchanged."
    )
    args_schema = EditArguments

    MAX_FILE_SIZE = 1_000_000

    def __init__(
        self,
        workspace_root: str | Path,
        tracker: FileSnapshotTracker,
    ) -> None:
        self.workspace_root = Path(workspace_root).resolve()
        self.tracker = tracker

        if not self.workspace_root.is_dir():
            raise NotADirectoryError(
                f"Workspace directory does not exist: "
                f"{self.workspace_root}"
            )

        if tracker.workspace_root != self.workspace_root:
            raise ValueError(
                "File tracker and Edit Tool must use the same workspace."
            )

    def execute(self, arguments: BaseModel) -> ToolResult:
        """Validate and atomically apply one exact-string replacement."""

        args = EditArguments.model_validate(arguments)

        requested_path = Path(args.path)

        if requested_path.is_absolute():
            return ToolResult(
                success=False,
                output="",
                error="Absolute paths are not allowed.",
            )

        try:
            file_path = (
                self.workspace_root / requested_path
            ).resolve(strict=True)

            file_path.relative_to(self.workspace_root)

        except FileNotFoundError:
            return ToolResult(
                success=False,
                output="",
                error=f"File not found: {args.path}",
            )

        except ValueError:
            return ToolResult(
                success=False,
                output="",
                error="Access denied: path is outside the workspace.",
            )

        except OSError:
            return ToolResult(
                success=False,
                output="",
                error="Unable to resolve the requested file path.",
            )

        if not file_path.is_file():
            return ToolResult(
                success=False,
                output="",
                error="The requested path is not a regular file.",
            )

        relative_path = str(
            file_path.relative_to(self.workspace_root)
        )

        # The file must have been read in this session.
        if not self.tracker.has_been_read(relative_path):
            return ToolResult(
                success=False,
                output="",
                error="File must be read before it can be edited.",
            )

        # Reject files changed since the last recorded read.
        try:
            if not self.tracker.verify_unchanged(relative_path):
                return ToolResult(
                    success=False,
                    output="",
                    error="File has changed since it was read. Read it again.",
                )
        except (OSError, ValueError):
            return ToolResult(
                success=False,
                output="",
                error="Unable to verify the file snapshot.",
            )

        temporary_path: Path | None = None

        try:
            original_stat = file_path.stat()

            if original_stat.st_size > self.MAX_FILE_SIZE:
                return ToolResult(
                    success=False,
                    output="",
                    error="File exceeds the 1 MB size limit.",
                )

            original_bytes = file_path.read_bytes()
            original_content = original_bytes.decode("utf-8")

            # Check again after reading the content to reduce
            # the chance of editing a concurrently modified file.
            if not self.tracker.verify_unchanged(relative_path):
                return ToolResult(
                    success=False,
                    output="",
                    error="File changed during editing. Read it again.",
                )

            match_count = original_content.count(args.old_string)

            if match_count == 0:
                return ToolResult(
                    success=False,
                    output="",
                    error="Target text was not found in the file.",
                )

            if match_count > 1:
                return ToolResult(
                    success=False,
                    output="",
                    error=(
                        f"Target text is ambiguous: found "
                        f"{match_count} matches. Provide a more specific "
                        "exact string."
                    ),
                )

            updated_content = original_content.replace(
                args.old_string,
                args.new_string,
                1,
            )

            updated_bytes = updated_content.encode("utf-8")

            if len(updated_bytes) > self.MAX_FILE_SIZE:
                return ToolResult(
                    success=False,
                    output="",
                    error="Updated content exceeds the 1 MB size limit.",
                )

            # Write a temporary file in the same directory.
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=file_path.parent,
                prefix=".forge-edit-",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(updated_bytes)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())

            # Preserve the existing file's permission bits.
            os.chmod(
                temporary_path,
                original_stat.st_mode,
            )

            # Check once more immediately before replacement.
            if not self.tracker.verify_unchanged(relative_path):
                return ToolResult(
                    success=False,
                    output="",
                    error="File changed before replacement. Read it again.",
                )

            os.replace(temporary_path, file_path)
            temporary_path = None

            # Update the snapshot after a successful edit.
            self.tracker.record_read(relative_path)

            return ToolResult(
                success=True,
                output=f"Successfully edited: {relative_path}",
                metadata={
                    "path": relative_path,
                    "replacements": 1,
                    "size_bytes": len(updated_bytes),
                    "snapshot_updated": True,
                },
            )

        except UnicodeDecodeError:
            return ToolResult(
                success=False,
                output="",
                error="The requested file is not valid UTF-8 text.",
            )

        except (OSError, ValueError):
            return ToolResult(
                success=False,
                output="",
                error="Unable to edit the requested file safely.",
            )

        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass
