
"""Application configuration for FORGE."""

from enum import Enum
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PermissionMode(str, Enum):
    """Available FORGE permission modes."""

    ASK = "ask"
    ACCEPT_EDITS = "accept-edits"
    PLAN = "plan"
    BYPASS = "bypass"


class ForgeSettings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="FORGE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    permission_mode: PermissionMode = PermissionMode.ASK

    max_turns: int = Field(default=20, ge=1, le=100)

    max_tokens: int = Field(default=32_000, ge=1_000)

    max_cost_usd: float = Field(default=0.60, gt=0)

    workspace_root: Path | None = None

    def get_workspace_root(self) -> Path:
        """Return the configured workspace or current directory."""

        if self.workspace_root is not None:
            return self.workspace_root.expanduser().resolve()

        return Path.cwd().resolve()
