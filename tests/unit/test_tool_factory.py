
"""Integration tests for the FORGE tool factory."""

from pathlib import Path

import pytest

from forge.tools.factory import create_tool_registry


def test_factory_creates_tool_registry(tmp_path: Path) -> None:
    registry = create_tool_registry(tmp_path)

    assert registry is not None


def test_factory_registers_all_five_tools(tmp_path: Path) -> None:
    registry = create_tool_registry(tmp_path)

    expected_tools = {"read", "write", "edit", "glob", "grep"}

    registered_tools = {
        tool["name"]
        for tool in registry.list_tools()
    }

    assert registered_tools == expected_tools

    for name in expected_tools:
        assert registry.get(name) is not None


def test_factory_rejects_nonexistent_workspace(
    tmp_path: Path,
) -> None:
    missing_workspace = tmp_path / "missing"

    with pytest.raises(NotADirectoryError):
        create_tool_registry(missing_workspace)
