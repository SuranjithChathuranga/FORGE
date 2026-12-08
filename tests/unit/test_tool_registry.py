
from pydantic import BaseModel

from forge.tools.base import BaseTool, ToolResult
from forge.tools.registry import ToolRegistry


class ExampleArguments(BaseModel):
    message: str


class ExampleTool(BaseTool):
    name = "example"
    description = "Example test tool"
    args_schema = ExampleArguments

    def execute(self, arguments: BaseModel) -> ToolResult:
        return ToolResult(
            success=True,
            output=arguments.message,
        )


def test_register_and_get_tool() -> None:
    registry = ToolRegistry()
    tool = ExampleTool()

    registry.register(tool)

    assert registry.get("example") is tool


def test_duplicate_registration_is_rejected() -> None:
    registry = ToolRegistry()
    registry.register(ExampleTool())

    try:
        registry.register(ExampleTool())
        assert False, "Duplicate registration should fail."
    except ValueError:
        pass


def test_list_registered_tools() -> None:
    registry = ToolRegistry()
    registry.register(ExampleTool())

    tools = registry.list_tools()

    assert len(tools) == 1
    assert tools[0]["name"] == "example"


def test_execute_tool_successfully() -> None:
    registry = ToolRegistry()
    registry.register(ExampleTool())

    result = registry.execute(
        "example",
        {"message": "Hello FORGE"},
    )

    assert result.success is True
    assert result.output == "Hello FORGE"


def test_execute_unknown_tool() -> None:
    registry = ToolRegistry()

    result = registry.execute("missing", {})

    assert result.success is False
    assert result.error is not None


def test_execute_with_invalid_arguments() -> None:
    registry = ToolRegistry()
    registry.register(ExampleTool())

    result = registry.execute("example", {"wrong_field": 123})

    assert result.success is False
    assert "Invalid tool arguments" in result.error
