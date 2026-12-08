# FORGE — Agentic AI Coding Assistant

**An AI-powered repository analysis assistant built with Python and CrewAI.**

FORGE is a command-line application designed to help developers understand software repositories through natural-language instructions. It uses CrewAI to coordinate an AI agent with repository inspection tools, allowing users to request codebase analysis and receive structured technical explanations.

> **Current implementation status:** FORGE currently provides a working, read-only repository analysis workflow. Although file-writing and editing tools exist in the internal tool registry, they are not exposed to the CrewAI agent. Autonomous code modification and shell execution are not currently implemented.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Current Features](#current-features)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Available Tools](#available-tools)
- [Testing](#testing)
- [Security Considerations](#security-considerations)
- [Current Limitations](#current-limitations)
- [Future Improvements](#future-improvements)
- [Documentation](#documentation)

---

## Project Overview

FORGE aims to provide an intelligent software engineering assistant capable of understanding project structures, inspecting source code, identifying implementation details, and explaining technical findings.

The current implementation uses:

- CrewAI for agent orchestration.
- Python for application logic.
- Pydantic for structured tool arguments and validation.
- Typer for the command-line interface.
- Rich for terminal output.
- OpenAI models through CrewAI's LLM integration.

The application follows a modular architecture that separates the CLI, agent, orchestration, configuration, provider integration, and tool runtime.

## Current Features

- Natural-language repository analysis through the CLI.
- CrewAI-powered repository analysis agent.
- Workspace-aware file inspection.
- Typed tool argument validation using Pydantic.
- Centralized tool registry.
- File reading with snapshot-based stale-file protection.
- File-writing and exact-match editing tools in the internal registry.
- File discovery using Glob.
- Text searching using Grep.
- Exclusion of common dependency and cache directories.
- Symlink filtering in repository search tools.
- Environment-based application configuration.
- Structured terminal output using Rich.
- Unit tests using pytest.
- Code-quality checks using Ruff.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| CrewAI | Agent orchestration |
| OpenAI API | Language model integration |
| Pydantic | Data validation and schemas |
| Pydantic Settings | Application configuration |
| Typer | CLI framework |
| Rich | Terminal presentation |
| GitPython | Git repository integration dependency |
| python-dotenv | Environment variable loading |
| uv | Python project and dependency management |
| pytest | Automated testing |
| Ruff | Linting and code quality |

## Architecture

The current application consists of the following main layers:

1. **CLI Layer:** Accepts user prompts and displays results.
2. **Agent Layer:** Defines the repository-analysis agent.
3. **Orchestration Layer:** Creates and executes the CrewAI task.
4. **Tool Runtime:** Registers tools and validates their arguments.
5. **Provider Layer:** Configures the language model.
6. **Configuration Layer:** Loads application settings.

The CrewAI agent currently receives three read-only tools: Read, Glob, and Grep.

See [Architecture Documentation](docs/ARCHITECTURE.md) for further details.

## Project Structure

```text
Project-FORGE/
│
├── src/
│   └── forge/
│       ├── agents/
│       │   └── coding_agent.py
│       │
│       ├── orchestrator/
│       │   └── crew.py
│       │
│       ├── providers/
│       │   └── llm.py
│       │
│       ├── tools/
│       │   ├── base.py
│       │   ├── registry.py
│       │   ├── factory.py
│       │   ├── crewai_adapter.py
│       │   ├── read.py
│       │   ├── write.py
│       │   ├── edit.py
│       │   ├── glob.py
│       │   ├── grep.py
│       │   └── ignore.py
│       │
│       ├── config.py
│       └── cli.py
│
├── tests/
│   └── unit/
│
├── docs/
│   ├── architecture/
│   ├── adr/
│   ├── security/
│   ├── testing/
│   ├── ARCHITECTURE.md
│   ├── SECURITY.md
│   └── TESTING.md
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

*The structure above summarizes the principal project modules; additional files may exist.*

## System Requirements

- Windows, macOS, or Linux.
- Python 3.12.
- uv package manager.
- An OpenAI API key with appropriate API access.
- Internet connectivity for live language-model requests.

## Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd Project-FORGE
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root.

```env
OPENAI_API_KEY=your_openai_api_key
FORGE_LLM_MODEL=openai/gpt-4o-mini
```

Replace the placeholder with your own API key.

**Security:** Never commit `.env` or expose your API key in source code, screenshots, logs, or public repositories.

### 4. Verify the installation

```bash
uv run forge --help
```

## Configuration

FORGE uses Pydantic Settings to load configuration values.

| Setting | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | Required | OpenAI API authentication |
| `FORGE_LLM_MODEL` | `openai/gpt-4o-mini` | Language model |
| `FORGE_PERMISSION_MODE` | `ask` | Permission mode setting |
| `FORGE_MAX_TURNS` | `20` | Maximum configured turns |
| `FORGE_MAX_TOKENS` | `32000` | Maximum configured tokens |
| `FORGE_MAX_COST_USD` | `0.60` | Configured cost limit |
| `FORGE_WORKSPACE_ROOT` | Current directory | Workspace path |

Note: Configuration fields do not necessarily imply that every corresponding enforcement mechanism is implemented in the current execution workflow.

## Usage

### Display help

```powershell
uv run forge --help
```

### Display the welcome screen

```powershell
uv run forge
```

### Analyze a repository

```powershell
uv run forge -p "Explain this repository architecture"
```

### Find implementation details

```powershell
uv run forge -p "Find the main application entry point and explain its responsibilities"
```

### Analyze project quality

```powershell
uv run forge -p "Review the repository structure and identify potential code quality improvements"
```

FORGE uses the current working directory as its default workspace.

Live analysis requires a valid API configuration and may incur OpenAI API charges.

## Available Tools

The internal tool registry currently contains five tools.

| Tool | Purpose | Exposed to CrewAI agent |
|---|---|---|
| Read | Read repository files | Yes |
| Write | Create new files | No |
| Edit | Apply exact-match file edits | No |
| Glob | Discover files | Yes |
| Grep | Search file contents | Yes |

The Write and Edit tools are registered internally but are not currently available to the CrewAI agent.

The Read, Write, and Edit implementations share file snapshot tracking to help protect against stale-file operations.

## Testing

Run all unit tests:

```powershell
uv run pytest tests/unit/ -v
```

Run lint checks:

```powershell
uv run ruff check src/forge tests/unit/
```

The latest recorded verification during development:

- **62 unit tests passed.**
- **Ruff checks passed.**

These are development verification results, not a claim of complete assignment-level test coverage or security certification.

See [Testing Documentation](docs/TESTING.md).

## Security Considerations

Security-related implementation considerations include:

- Workspace-aware file operations.
- Input validation using Pydantic.
- Path traversal checks in repository search tools.
- Symlink filtering.
- Exclusion of common dependency and cache directories.
- Snapshot-based stale-file protection.
- Environment-based API key configuration.
- Read-only tool exposure to the CrewAI agent.

A complete security assessment, including prompt-injection testing and threat analysis, remains part of the project documentation and future work.

See [Security Documentation](docs/SECURITY.md).

## Current Limitations

The current implementation is a functional foundation rather than a complete autonomous coding system.

The following capabilities are not yet implemented:

- Autonomous code editing by the CrewAI agent.
- Shell or terminal command execution.
- Interactive streaming TUI.
- Stream-JSON headless interface.
- JSON-RPC or MCP integration.
- Persistent agent sessions and checkpoint recovery.
- Multi-provider model routing.
- Automated test execution and self-repair.
- Full permission-policy enforcement across all execution modes.
- Complete sandboxed execution environment.

## Future Improvements

Planned development areas include:

1. Controlled write and edit operations with user approval.
2. Permission and policy enforcement.
3. Safe shell execution.
4. Interactive terminal experience.
5. Persistent session management.
6. Automated code verification.
7. Multi-provider LLM support.
8. MCP integration.
9. Repository context and memory management.
10. Security and performance benchmarking.

## Documentation

| Document | Description |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | System architecture and component responsibilities |
| [Security](docs/SECURITY.md) | Security considerations and threat model |
| [Testing](docs/TESTING.md) | Test strategy and verification results |
| [Architecture Decision Records](docs/adr/README.md) | Architecture decisions and rationale |

---

## Project Information

**Project:** FORGE — Agentic AI Coding Assistant
**Version:** 0.1.0
**Language:** Python 3.12
**Framework:** CrewAI
**Interface:** Command Line Interface (CLI)

**Development objective:** Build a modular, extensible AI-powered software engineering assistant using agentic AI principles and controlled repository tools.
