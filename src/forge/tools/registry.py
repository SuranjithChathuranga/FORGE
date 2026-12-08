
"""Typed tool registry for FORGE."""

from typing import Any

from pydantic import ValidationError

from forge.tools.base import BaseTool, ToolResult


class ToolRegistry:
    """Register, discover, validate and execute FORGE tools."""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a tool with duplicate-name protection."""

        if not tool.name.strip():
            raise ValueError("Tool name cannot be empty.")

        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")

        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool:
        """Retrieve a registered tool by name."""

        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")

        return self._tools[name]

    def list_tools(self) -> list[dict[str, Any]]:
        """Return definitions of all registered tools."""

        return [
            tool.get_definition()
            for tool in self._tools.values()
        ]

    def execute(
        self,
        name: str,
        arguments: dict[str, Any],
    ) -> ToolResult:
        """Validate arguments and execute the selected tool."""

        try:
            tool = self.get(name)
            validated_arguments = tool.args_schema.model_validate(
                arguments
            )

        except KeyError as exc:
            return ToolResult(
                success=False,
                output="",
                error=str(exc),
            )

        except ValidationError as exc:
            return ToolResult(
                success=False,
                output="",
                error=f"Invalid tool arguments: {exc}",
            )

        result = tool.execute(validated_arguments)

        if not isinstance(result, ToolResult):
            return ToolResult(
                success=False,
                output="",
                error="Tool returned an invalid result type.",
            )

        return result
