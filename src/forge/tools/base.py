
"""Base interfaces and data models for FORGE tools."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ToolResult(BaseModel):
    """Structured result returned by a FORGE tool."""

    model_config = ConfigDict(extra="forbid")

    success: bool
    output: str
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class BaseTool(ABC):
    """Abstract interface implemented by all FORGE tools."""

    name: str
    description: str
    args_schema: type[BaseModel]

    @abstractmethod
    def execute(self, arguments: BaseModel) -> ToolResult:
        """Execute the tool using validated arguments."""
        raise NotImplementedError

    def get_definition(self) -> dict[str, Any]:
        """Return the tool definition for the agent."""

        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.args_schema.model_json_schema(),
        }
