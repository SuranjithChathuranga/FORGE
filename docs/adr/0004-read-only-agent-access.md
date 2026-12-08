# ADR-0004: Read-Only Tool Access for the Current Agent

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

FORGE includes tools capable of creating and editing files. Exposing write operations before a complete approval and permission system exists would increase operational risk.

## Decision

Expose only Read, Glob, and Grep through the CrewAI adapter.

Write and Edit remain registered internally but are not provided to the current CrewAI agent.

## Rationale

- Limits the agent's available capabilities.
- Reduces the risk of unintended repository modifications.
- Allows repository analysis to be developed and tested independently.
- Creates a controlled foundation for future write authorization.

## Consequences

**Positive:**
- Current agent workflow is read-only.
- File modification is not directly available through its registered tools.
- Tool registration and agent access remain separate.

**Trade-offs:**
- The agent cannot autonomously implement requested code changes.
- A future permission and approval workflow is required before write tools are exposed.

**Security note:** Read-only access does not prevent sensitive information from being transmitted to an external language model provider.