
"""Adapters that expose FORGE tools to CrewAI."""

import json
from typing import Any

from crewai.tools import BaseTool as CrewAITool
from pydantic import BaseModel, PrivateAttr

from forge.tools.registry import ToolRegistry

READ_ONLY_TOOLS = ("read", "glob", "grep")


class ForgeToolAdapter(CrewAITool):
    """Adapt a registered FORGE tool to CrewAI's tool interface."""

    args_schema: type[BaseModel]

    _registry: ToolRegistry = PrivateAttr()
    _forge_tool_name: str = PrivateAttr()

    def __init__(
        self,
        registry: ToolRegistry,
        forge_tool_name: str,
    ) -> None:
        forge_tool = registry.get(forge_tool_name)

        super().__init__(
            name=forge_tool.name,
            description=forge_tool.description,
            args_schema=forge_tool.args_schema,
        )

        self._registry = registry
        self._forge_tool_name = forge_tool_name

    def _run(self, **kwargs: Any) -> str:
        """Execute the original FORGE tool through its registry."""

        result = self._registry.execute(
            self._forge_tool_name,
            kwargs,
        )

        if not result.success:
            return f"FORGE tool error: {result.error}"

        response = result.output or "(No matching content found.)"

        if result.metadata:
            response += (
                "\n\nTool metadata: "
                + json.dumps(result.metadata, ensure_ascii=False)
            )

        return response


def create_crewai_tools(
    registry: ToolRegistry,
) -> list[ForgeToolAdapter]:
    """Create CrewAI adapters for approved read-only tools."""

    return [
        ForgeToolAdapter(registry, tool_name)
        for tool_name in READ_ONLY_TOOLS
    ]
