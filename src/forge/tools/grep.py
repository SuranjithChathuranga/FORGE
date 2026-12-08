
"""Workspace-safe text search tool for FORGE."""

from pathlib import Path

from pydantic import BaseModel, Field

from forge.tools.base import BaseTool, ToolResult
from forge.tools.ignore import is_excluded_path


class GrepArguments(BaseModel):
    """Arguments accepted by the Grep tool."""

    pattern: str = Field(
        min_length=1,
        description="Text to search for inside workspace files.",
    )
    file_pattern: str = Field(
        default="**/*",
        min_length=1,
        description="Glob pattern identifying files to search.",
    )
    max_results: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Maximum number of matching lines.",
    )
    case_sensitive: bool = Field(
        default=True,
        description="Whether the search should be case-sensitive.",
    )


class GrepTool(BaseTool):
    """Search text inside files in the configured workspace."""

    name = "grep"
    description = (
        "Search for text inside repository files. Automatically excludes "
        "dependency, cache, and build directories. Returns matching paths, "
        "line numbers, and matching lines."
    )
    args_schema = GrepArguments

    def __init__(self, workspace_root: str | Path) -> None:
        self.workspace_root = Path(workspace_root).resolve()

        if not self.workspace_root.is_dir():
            raise NotADirectoryError(
                f"Workspace does not exist: {self.workspace_root}"
            )

    def execute(self, arguments: BaseModel) -> ToolResult:
        """Search workspace files for matching text."""

        args = GrepArguments.model_validate(arguments)
        pattern_path = Path(args.file_pattern)

        if pattern_path.is_absolute() or ".." in pattern_path.parts:
            return ToolResult(
                success=False,
                output="",
                error=(
                    "Invalid file pattern: paths must stay "
                    "inside the workspace."
                ),
            )

        search_pattern = (
            args.pattern if args.case_sensitive else args.pattern.casefold()
        )

        matches: list[str] = []
        scanned_files = 0

        try:
            for candidate in self.workspace_root.glob(args.file_pattern):
                try:
                    candidate_relative = candidate.relative_to(
                        self.workspace_root
                    )

                    if is_excluded_path(candidate_relative):
                        continue

                    if candidate.is_symlink():
                        continue

                    resolved = candidate.resolve(strict=True)
                    relative = resolved.relative_to(self.workspace_root)

                    if is_excluded_path(relative):
                        continue

                except (ValueError, OSError):
                    continue

                if not resolved.is_file():
                    continue

                try:
                    if resolved.stat().st_size > 1_000_000:
                        continue

                    content = resolved.read_text(encoding="utf-8")

                except (OSError, UnicodeDecodeError):
                    continue

                scanned_files += 1

                for line_number, line in enumerate(
                    content.splitlines(),
                    start=1,
                ):
                    searchable_line = (
                        line if args.case_sensitive else line.casefold()
                    )

                    if search_pattern in searchable_line:
                        matches.append(
                            f"{relative.as_posix()}:{line_number}: {line}"
                        )

                        if len(matches) >= args.max_results:
                            return ToolResult(
                                success=True,
                                output="\n".join(matches),
                                metadata={
                                    "pattern": args.pattern,
                                    "scanned_files": scanned_files,
                                    "returned_matches": len(matches),
                                    "truncated": True,
                                },
                            )

            return ToolResult(
                success=True,
                output="\n".join(matches),
                metadata={
                    "pattern": args.pattern,
                    "scanned_files": scanned_files,
                    "returned_matches": len(matches),
                    "truncated": False,
                },
            )

        except (OSError, ValueError) as exc:
            return ToolResult(
                success=False,
                output="",
                error=f"Unable to search workspace: {exc}",
            )
