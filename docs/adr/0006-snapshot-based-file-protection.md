# ADR-0006: Snapshot-Based File Modification Protection

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

A file may change after an earlier read operation. Applying an edit using outdated contents could overwrite newer developer changes.

## Decision

Use shared file snapshot tracking in the repository tool infrastructure.

The Edit tool requires a previously recorded file snapshot and checks for unexpected file changes before applying an edit.

## Rationale

- Detects stale file state.
- Reduces accidental overwriting.
- Encourages read-before-edit behavior.
- Provides a foundation for safer future modification workflows.

## Consequences

**Positive:**
- Better protection against stale edits.
- Clearer relationship between file reads and edits.
- Testable file-state validation.

**Trade-offs:**
- Snapshot state must be maintained correctly.
- Concurrent operations still require careful handling.
- Snapshot validation is not a complete transaction or authorization system.