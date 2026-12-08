
"""Safe file-reading tool for FORGE."""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from forge.tools.base import BaseTool, ToolResult
from forge.tools.file_tracker import FileSnapshotTracker


class ReadArguments(BaseModel):
    """Arguments accepted by the Read tool."""

    path: str = Field(
        min_length=1,
        description="File path relative to the workspace root.",
    )
    start_line: int | None = Field(
        default=None,
        ge=1,
        description="First line to read (1-based).",
    )
    end_line: int | None = Field(
        default=None,
        ge=1,
        description="Last line to read (inclusive).",
    )


class ReadTool(BaseTool):
    """Read files and record their snapshots for the current session."""

    name = "read"
    description = (
        "Read a text file inside the repository workspace. "
        "Optional line numbers select a specific range."
    )
    args_schema = ReadArguments

    MAX_FILE_SIZE = 1_000_000

    def __init__(
        self,
        workspace_root: str | Path,
        tracker: FileSnapshotTracker | None = None,
    ) -> None:
        self.workspace_root = Path(workspace_root).resolve()

        if not self.workspace_root.is_dir():
            raise NotADirectoryError(
                f"Workspace directory does not exist: "
                f"{self.workspace_root}"
            )

        self.tracker = tracker or FileSnapshotTracker(
            self.workspace_root
        )

    def execute(self, arguments: BaseModel) -> ToolResult:
        """Read a file and record its content snapshot."""

        args = ReadArguments.model_validate(arguments)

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

        try:
            file_size = file_path.stat().st_size

            if file_size > self.MAX_FILE_SIZE:
                return ToolResult(
                    success=False,
                    output="",
                    error=(
                        "File is too large. Maximum supported size "
                        "is 1 MB."
                    ),
                )

            content = file_path.read_text(encoding="utf-8")

            # Record the file in the current session.
            self.tracker.record_read(args.path)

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
                error="Unable to read or track the requested file.",
            )

        lines = content.splitlines()
        total_lines = len(lines)

        start = args.start_line or 1
        end = args.end_line or total_lines

        if end < start:
            return ToolResult(
                success=False,
                output="",
                error="end_line cannot be smaller than start_line.",
            )

        if start > total_lines > 0:
            return ToolResult(
                success=False,
                output="",
                error="start_line exceeds the number of lines in the file.",
            )

        selected_lines = lines[start - 1:end]

        numbered_output = "\n".join(
            f"{line_number}: {line}"
            for line_number, line in enumerate(
                selected_lines,
                start=start,
            )
        )

        metadata: dict[str, Any] = {
            "path": str(file_path.relative_to(self.workspace_root)),
            "start_line": start,
            "end_line": min(end, total_lines),
            "total_lines": total_lines,
            "file_size_bytes": file_size,
            "snapshot_recorded": True,
        }

        return ToolResult(
            success=True,
            output=numbered_output,
            metadata=metadata,
        )
