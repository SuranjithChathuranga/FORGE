
"""Factory for creating and registering FORGE tools."""

from pathlib import Path

from forge.tools.edit import EditTool
from forge.tools.file_tracker import FileSnapshotTracker
from forge.tools.glob import GlobTool
from forge.tools.grep import GrepTool
from forge.tools.read import ReadTool
from forge.tools.registry import ToolRegistry
from forge.tools.write import WriteTool


def create_tool_registry(
    workspace_root: str | Path,
) -> ToolRegistry:
    """Create a registry containing all available FORGE tools."""

    root = Path(workspace_root).resolve()

    if not root.is_dir():
        raise NotADirectoryError(
            f"Workspace does not exist: {root}"
        )

    tracker = FileSnapshotTracker(root)

    registry = ToolRegistry()

    tools = [
        ReadTool(root, tracker=tracker),
        WriteTool(root),
        EditTool(root, tracker=tracker),
        GlobTool(root),
        GrepTool(root),
    ]

    for tool in tools:
        registry.register(tool)

    return registry
