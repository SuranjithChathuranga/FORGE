# ADR-0002: CrewAI for Agent Orchestration

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

FORGE needs an agent framework capable of coordinating language-model reasoning and repository inspection tools.

## Decision

Use CrewAI to define the repository-analysis agent, its task, and the execution workflow.

## Rationale

- Provides an established agent abstraction.
- Supports tool integration.
- Separates agent configuration from CLI implementation.
- Provides a foundation for future multi-agent workflows.

## Consequences

**Positive:**
- Structured agent and task definitions.
- Integration with supported LLM providers.
- Less custom orchestration code.

**Trade-offs:**
- Runtime behavior depends on the CrewAI framework.
- Live execution requires model-provider access and may incur API costs.
- Framework upgrades require regression testing.