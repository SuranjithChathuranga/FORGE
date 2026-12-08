# ADR-0003: Centralized Tool Registry

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

FORGE contains multiple repository tools. Directly constructing and executing tools throughout the application would create unnecessary coupling.

## Decision

Implement a centralized tool registry responsible for tool registration, lookup, argument validation, and execution.

Use a factory to create the registry and register the available tools.

## Rationale

- Provides a consistent execution interface.
- Separates tool definitions from tool discovery.
- Supports structured validation.
- Simplifies unit testing.
- Provides a foundation for future permission checks.

## Consequences

**Positive:**
- Consistent tool lifecycle.
- Easier addition of new tools.
- Centralized validation and error handling.

**Trade-offs:**
- The registry becomes an important runtime component.
- Tool authorization must be implemented separately from registration.