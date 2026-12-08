# ADR-0005: Pydantic for Tool Argument Validation

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

Repository tools receive structured arguments from the agent. Invalid or unexpected arguments can cause runtime errors or unsafe filesystem operations.

## Decision

Use Pydantic models to define tool argument schemas and validate inputs before execution.

Use a structured ToolResult model for tool responses.

## Rationale

- Provides explicit argument schemas.
- Supports type validation.
- Produces structured validation errors.
- Improves consistency across tools.
- Integrates with CrewAI tool adapters.

## Consequences

**Positive:**
- Predictable tool input structures.
- Improved validation and maintainability.
- Reusable result representation.

**Trade-offs:**
- Tool schemas must be maintained when functionality changes.
- Validation does not replace filesystem authorization or security checks.