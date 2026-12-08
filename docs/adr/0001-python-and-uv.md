# ADR-0001: Python and uv for Project Development

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

FORGE requires a maintainable Python environment with reproducible dependency management and support for modern Python development.

## Decision

Use Python 3.12 as the required runtime and uv for dependency and project management.

Project dependencies are defined in `pyproject.toml`, with the lockfile used to support reproducible installations.

## Rationale

- Python provides a mature ecosystem for AI and software engineering applications.
- CrewAI provides agent orchestration capabilities.
- uv provides fast dependency resolution and environment management.
- A defined Python version reduces environment inconsistency.

## Consequences

**Positive:**
- Consistent development environment.
- Centralized dependency configuration.
- Convenient installation and test commands.

**Trade-offs:**
- Developers must install a compatible Python version and uv.
- Dependency upgrades require compatibility testing.