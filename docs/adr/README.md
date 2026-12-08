# Architecture Decision Records

This directory contains the Architecture Decision Records (ADRs) documenting important technical decisions made during FORGE development.

## Accepted Decisions

| ADR | Decision |
|---|---|
| [ADR-0001](0001-python-and-uv.md) | Python and uv for project development |
| [ADR-0002](0002-crewai-orchestration.md) | CrewAI for agent orchestration |
| [ADR-0003](0003-centralized-tool-registry.md) | Centralized tool registry |
| [ADR-0004](0004-read-only-agent-access.md) | Read-only tool access for the current agent |
| [ADR-0005](0005-pydantic-validation.md) | Pydantic for tool argument validation |
| [ADR-0006](0006-snapshot-based-file-protection.md) | Snapshot-based file modification protection |

## ADR Format

Each record documents:

- Context: the problem or requirement.
- Decision: the selected technical approach.
- Rationale: why the approach was selected.
- Consequences: benefits and trade-offs.

These records describe decisions made for the current implementation. They do not imply that planned features have already been delivered.