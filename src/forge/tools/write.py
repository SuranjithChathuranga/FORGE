
"""Safe file-writing tool for FORGE."""

import os
import tempfile
from pathlib import Path

from pydantic import BaseModel, Field

from forge.tools.base import BaseTool, ToolResult


class WriteArguments(BaseModel):
    """Arguments accepted by the Write tool."""

    path: str = Field(
        min_length=1,
        description="New file path relative to the workspace root.",
    )
    content: str = Field(
        description="Text content to write into the new file.",
    )


class WriteTool(BaseTool):
    """Create new files safely inside a configured workspace."""

    name = "write"
    description = (
        "Create a new UTF-8 text file inside the repository workspace. "
        "Existing files are never overwritten."
    )
    args_schema = WriteArguments

    MAX_CONTENT_SIZE = 1_000_000

    def __init__(self, workspace_root: str | Path) -> None:
        self.workspace_root = Path(workspace_root).resolve()

        if not self.workspace_root.is_dir():
            raise NotADirectoryError(
                f"Workspace directory does not exist: "
                f"{self.workspace_root}"
            )

    def execute(self, arguments: BaseModel) -> ToolResult:
        """Create a new file using an atomic filesystem operation."""

        args = WriteArguments.model_validate(arguments)

        requested_path = Path(args.path)

        if requested_path.is_absolute():
            return ToolResult(
                success=False,
                output="",
                error="Absolute paths are not allowed.",
            )

        try:
            target_path = (
                self.workspace_root / requested_path
            ).resolve(strict=False)

            target_path.relative_to(self.workspace_root)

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

        if target_path == self.workspace_root:
            return ToolResult(
                success=False,
                output="",
                error="The workspace directory is not a file.",
            )

        content_bytes = args.content.encode("utf-8")

        if len(content_bytes) > self.MAX_CONTENT_SIZE:
            return ToolResult(
                success=False,
                output="",
                error="Content exceeds the 1 MB size limit.",
            )

        temporary_path: Path | None = None

        try:
            target_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            # Resolve again after creating parent directories.
            target_path = target_path.resolve(strict=False)
            target_path.relative_to(self.workspace_root)

            if target_path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error="File already exists. Overwriting is not allowed.",
                )

            # Create a temporary file in the target directory.
            # This keeps the temporary file on the same filesystem.
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=target_path.parent,
                prefix=".forge-",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)

                temporary_file.write(content_bytes)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())

            # Creating a hard link is atomic and fails if the target
            # already exists. This prevents accidental replacement.
            os.link(temporary_path, target_path)

            return ToolResult(
                success=True,
                output=f"Created file: {target_path}",
                metadata={
                    "path": str(
                        target_path.relative_to(self.workspace_root)
                    ),
                    "size_bytes": len(content_bytes),
                },
            )

        except FileExistsError:
            return ToolResult(
                success=False,
                output="",
                error="File already exists. Overwriting is not allowed.",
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
                error="Unable to create the requested file safely.",
            )

        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass
