
"""Workspace-safe file discovery tool for FORGE."""

from pathlib import Path

from pydantic import BaseModel, Field

from forge.tools.base import BaseTool, ToolResult
from forge.tools.ignore import is_excluded_path


class GlobArguments(BaseModel):
    """Arguments accepted by the Glob tool."""

    pattern: str = Field(
        min_length=1,
        description="File pattern relative to the workspace, e.g. **/*.py.",
    )
    max_results: int = Field(
        default=200,
        ge=1,
        le=1000,
        description="Maximum number of matching files.",
    )


class GlobTool(BaseTool):
    """Find files inside the configured workspace."""

    name = "glob"
    description = (
        "Find files using a glob pattern inside the repository workspace. "
        "Automatically excludes dependency, cache, and build directories."
    )
    args_schema = GlobArguments

    def __init__(self, workspace_root: str | Path) -> None:
        self.workspace_root = Path(workspace_root).resolve()

        if not self.workspace_root.is_dir():
            raise NotADirectoryError(
                f"Workspace directory does not exist: {self.workspace_root}"
            )

    def execute(self, arguments: BaseModel) -> ToolResult:
        """Return matching workspace files."""

        args = GlobArguments.model_validate(arguments)
        pattern_path = Path(args.pattern)

        if pattern_path.is_absolute():
            return ToolResult(
                success=False,
                output="",
                error="Absolute patterns are not allowed.",
            )

        if ".." in pattern_path.parts:
            return ToolResult(
                success=False,
                output="",
                error="Parent-directory traversal is not allowed.",
            )

        try:
            matches: list[str] = []

            for candidate in self.workspace_root.glob(args.pattern):
                try:
                    candidate_relative = candidate.relative_to(
                        self.workspace_root
                    )

                    if is_excluded_path(candidate_relative):
                        continue

                    resolved = candidate.resolve(strict=False)
                    relative = resolved.relative_to(self.workspace_root)

                    if is_excluded_path(relative):
                        continue

                except (ValueError, OSError):
                    continue

                if not resolved.is_file():
                    continue

                matches.append(relative.as_posix())

            matches = sorted(set(matches))

            total_matches = len(matches)
            limited_matches = matches[:args.max_results]

            return ToolResult(
                success=True,
                output="\n".join(limited_matches),
                metadata={
                    "pattern": args.pattern,
                    "total_matches": total_matches,
                    "returned_matches": len(limited_matches),
                    "truncated": total_matches > args.max_results,
                },
            )

        except (OSError, ValueError) as exc:
            return ToolResult(
                success=False,
                output="",
                error=f"Unable to search workspace: {exc}",
            )
