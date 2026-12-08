# FORGE – Final Project Submission Report

**Project:** FORGE – Agentic AI Coding Assistant  
**Developer:** Suranjith Chathuranga  
**Date:** 8 December 2026  
**Repository:** https://github.com/SuranjithChathuranga/FORGE  
**Branch:** master  
**Initial Commit:** `2354afd`

## 1. Executive Summary

FORGE is an Agentic AI Coding Assistant developed using Python and CrewAI. It provides a command-line interface for submitting natural-language tasks and analyzing software repositories.

The implemented version focuses on a functional, read-only repository-analysis workflow. It includes CrewAI agent orchestration, a centralized tool registry, validated repository tools, file-access safeguards, automated unit tests, and technical documentation.

## 2. Project Objectives

The main objectives are:

- Develop an AI coding assistant using CrewAI.
- Accept natural-language instructions through a CLI.
- Explore and understand software repositories.
- Implement reusable and validated development tools.
- Establish workspace boundaries and file-access safeguards.
- Provide automated testing and technical documentation.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| CrewAI | Agent orchestration |
| OpenAI GPT-4o-mini | Language model |
| Typer | Command-line interface |
| Rich | Terminal presentation |
| Pydantic | Data validation |
| uv | Dependency management |
| pytest | Unit testing |
| Ruff | Code quality |
| Git and GitHub | Version control |

## 4. Implemented Features

### 4.1 Command-Line Interface

FORGE provides a CLI for accepting natural-language prompts.

Example:

```powershell
uv run forge --help
```

Example task:

```powershell
uv run forge -p "Explain this repository"
```

### 4.2 CrewAI Agent Orchestration

CrewAI is used to configure and execute the coding assistant agent. The agent receives a task and can use approved repository exploration tools.

### 4.3 Centralized Tool Registry

Five tools are implemented:

- Read
- Write
- Edit
- Glob
- Grep

The registry provides a consistent interface and Pydantic-based input validation.

The agent currently receives only the Read, Glob, and Grep tools. Write and Edit are implemented in the internal registry but are not exposed to the agent.

### 4.4 Repository Exploration

The implemented functionality supports:

- Reading repository files.
- Discovering files through glob patterns.
- Searching file contents.
- Applying workspace boundaries and exclusions.

Grep currently uses Python-based searching rather than an external ripgrep executable.

### 4.5 File Protection

The project includes workspace-safe path handling and snapshot-based file tracking to help identify stale-file operations.

## 5. Architecture

The main components are:

| Component | Responsibility |
|---|---|
| CLI | Accepts user prompts |
| Agent | Defines the coding assistant |
| Orchestrator | Coordinates CrewAI execution |
| Providers | Configures the language model |
| Tool Registry | Registers and manages tools |
| Tool Adapter | Exposes approved tools to CrewAI |
| Repository Context | Provides repository information |
| File Tracker | Supports snapshot-based protection |

See `docs/ARCHITECTURE.md` for further details.

## 6. Testing and Quality Assurance

### 6.1 Unit Tests

The latest verified unit test result was:

```text
62 passed in 5.69s
```

Tests cover the implemented tools and supporting components, including Read, Write, Edit, Glob, Grep, file tracking, repository functionality, tool factory, and tool registry.

### 6.2 Code Quality

Ruff verification returned:

```text
All checks passed!
```

### 6.3 Reproduction Commands

```powershell
uv run ruff check src/forge tests/unit/
```

```powershell
uv run pytest tests/unit/ -v
```

Coverage and mutation-testing targets have not been independently verified.

## 7. Security Assessment

Security considerations include:

- Workspace-safe path handling.
- Restricted agent access to read-only tools.
- Pydantic input validation.
- Snapshot-based file tracking.
- Exclusion handling.
- Environment-variable configuration for API credentials.
- Git exclusion of `.env` and local runtime files.

The design-level security assessment and threat model are documented in `docs/SECURITY.md`.

This is not a claim that an independent penetration test or comprehensive red-team exercise has been completed.

## 8. Architecture Decision Records

Six ADRs document important technical decisions:

1. Python and uv.
2. CrewAI orchestration.
3. Centralized tool registry.
4. Read-only agent access.
5. Pydantic validation.
6. Snapshot-based file protection.

See `docs/adr/`.

## 9. Current Limitations and Future Improvements

The delivered implementation does not yet cover every requirement in the original assignment specification.

Outstanding or unverified capabilities include:

- Interactive streaming TUI.
- JSON-RPC interface.
- MCP integration.
- Persistent shell execution.
- Agent-controlled file editing and writing.
- Advanced permission modes and policy enforcement.
- Multi-provider model routing and failover.
- Advanced context compaction and memory.
- Checkpoint and session recovery.
- OpenTelemetry integration.
- Automated benchmark evidence.
- At least 85% code coverage.
- At least 60% mutation score.
- Comprehensive red-team testing.

These limitations are documented to accurately represent the delivered project.

## 10. GitHub and Version Control

The project is hosted at:

https://github.com/SuranjithChathuranga/FORGE

The initial commit is:

`2354afd`

The `master` branch was successfully pushed to `origin/master`. The local Git working tree was verified as clean and synchronized with the remote branch.

## 11. Conclusion

FORGE demonstrates a working foundation for an Agentic AI Coding Assistant using Python and CrewAI.

The delivered implementation combines a command-line interface, CrewAI orchestration, a centralized validated tool registry, repository exploration, file-access safeguards, automated unit tests, and technical documentation.

Several advanced assignment requirements remain outstanding. Nevertheless, the implemented system provides a documented foundation for future development toward the full proposed architecture.

---

**End of Report**