"""Default directory exclusions for FORGE repository tools."""


EXCLUDED_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        ".mypy_cache",
        ".tox",
        "node_modules",
        "build",
        "dist",
        ".next",
        ".turbo",
    }
)


def is_excluded_path(relative_path) -> bool:
    """Return True if a relative path contains an excluded directory."""

    return any(
        part.casefold() in EXCLUDED_DIRS
        for part in relative_path.parts
    )