# FORGE — System Architecture

**Version:** 0.1.0
**Architecture status:** Current implementation
**Primary framework:** CrewAI
**Language:** Python 3.12

## 1. Introduction

FORGE follows a modular, layered architecture designed to separate user interaction, agent orchestration, language-model integration, repository tools, and application configuration.

The current implementation provides a read-only repository analysis workflow. A user submits a natural-language task through the CLI. The application creates a CrewAI agent, provides it with repository inspection tools, executes the task, and presents the resulting analysis in the terminal.

The architecture is designed to support future extensions, including controlled code editing, execution policies, session management, and additional interfaces.

## 2. Architectural Goals

The architecture aims to provide:

- Separation of concerns between application components.
- A centralized and reusable tool registry.
- Typed tool arguments and structured execution results.
- Workspace-aware repository operations.
- Controlled access to repository inspection capabilities.
- Replaceable language-model configuration.
- Testable and maintainable Python modules.
- An extensible foundation for future agent capabilities.

## 3. High-Level Architecture

```mermaid
flowchart TD
    U[Developer / User]
    CLI[CLI Layer<br/>Typer + Rich]
    CONFIG[Configuration<br/>Pydantic Settings]
    CREW[Orchestration Layer<br/>CrewAI Crew]
    AGENT[Repository Analysis Agent]
    LLM[LLM Provider<br/>OpenAI]
    ADAPTER[CrewAI Tool Adapter]
    REG[Tool Registry]
    READ[Read Tool]
    GLOB[Glob Tool]
    GREP[Grep Tool]
    WRITE[Write Tool]
    EDIT[Edit Tool]
    FS[Project Workspace]
    RESULT[Analysis Result]

    U --> CLI
    CLI --> CONFIG
    CLI --> CREW
    CREW --> AGENT
    AGENT --> LLM
    AGENT --> ADAPTER
    ADAPTER --> REG
    REG --> READ
    REG --> GLOB
    REG --> GREP
    REG --> WRITE
    REG --> EDIT
    READ --> FS
    GLOB --> FS
    GREP --> FS
    WRITE --> FS
    EDIT --> FS
    AGENT --> RESULT
    RESULT --> CLI

    style WRITE stroke-dasharray: 5 5
    style EDIT stroke-dasharray: 5 5
```

**Important:** Write and Edit are registered in the internal tool registry but are not exposed to the current CrewAI agent. The diagram shows registry capabilities, not permissions granted to the agent.

## 4. Architectural Layers

### 4.1 CLI Layer

**Location:** `src/forge/cli.py`

The CLI is the main entry point for users.

Responsibilities:

- Accept natural-language tasks.
- Display application information.
- Read the configured workspace.
- Initialize the tool registry.
- Create the repository-analysis Crew.
- Execute the CrewAI workflow.
- Display the analysis result.
- Handle supported execution errors and keyboard interruption.

Technologies:

- Typer
- Rich

Example:

```powershell
uv run forge -p "Explain this repository architecture"
```

### 4.2 Configuration Layer

**Location:** `src/forge/config.py`

The configuration layer uses Pydantic Settings to manage application configuration.

The `ForgeSettings` class defines:

- Permission mode.
- Maximum configured turns.
- Maximum configured tokens.
- Maximum configured cost.
- Workspace root.

The default workspace is the current working directory. An explicitly configured workspace is resolved to an absolute path.

Configuration values can be loaded from environment variables and the project `.env` file.

**Implementation note:** Defining a configuration setting does not automatically mean that a complete runtime enforcement mechanism exists for it.

### 4.3 Agent Layer

**Location:** `src/forge/agents/coding_agent.py`

The agent layer defines the CrewAI repository-analysis agent.

The current agent:

- Uses the role of Senior Software Engineer and Repository Analyst.
- Receives a repository-analysis objective.
- Uses the configured LLM provider.
- Receives read-only repository inspection tools.
- Does not have delegation enabled.
- Has a configured iteration limit and execution timeout.

The agent is instructed to use repository evidence rather than make unsupported assumptions.

It must not claim to have modified files or executed tests unless those actions actually occurred.

### 4.4 Orchestration Layer

**Location:** `src/forge/orchestrator/crew.py`

The orchestration layer creates the CrewAI Crew and its associated task.

Responsibilities include:

- Validating the user's task.
- Defining the repository-analysis objective.
- Establishing the analysis instructions.
- Associating the task with the coding agent.
- Starting execution through CrewAI.

The orchestration instructions prioritize relevant project files and request evidence-based findings.

The current workflow is focused on repository analysis rather than autonomous implementation.

### 4.5 Provider Layer

**Location:** `src/forge/providers/llm.py`

The provider layer creates the CrewAI language-model configuration.

Current provider:

- OpenAI through CrewAI's LLM integration.

The provider configuration:

- Loads environment variables.
- Checks for the OpenAI API key.
- Reads the configured model name.
- Uses the default model when no model override is provided.
- Configures temperature, token limit, and timeout.

Default model:

`openai/gpt-4o-mini`

API requests occur when the CrewAI workflow executes, not merely when the provider object is created.

### 4.6 Tool Runtime Layer

**Location:** `src/forge/tools/`

The tool runtime provides a centralized way to define, register, validate, and execute repository tools.

Its main components are:

| Component | Responsibility |
|---|---|
| `base.py` | Base tool interface and structured result model |
| `registry.py` | Tool registration, lookup, validation, execution |
| `factory.py` | Creation and registration of tool instances |
| `crewai_adapter.py` | Exposes selected FORGE tools through CrewAI |
| `ignore.py` | Common excluded directory definitions |

#### Tool execution flow

```mermaid
flowchart TD
    A[CrewAI Agent]
    B[FORGE Tool Adapter]
    C[Tool Registry]
    D[Argument Validation]
    E[Selected Tool]
    F[Tool Result]
    G[Agent]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

The registry validates arguments using Pydantic models and returns structured `ToolResult` objects.

The result model contains:

- `success`
- `output`
- `error`
- `metadata`

The CrewAI adapter converts tool results into text that can be consumed by the agent.

### 4.7 Repository Tools

The current tool registry contains five tools.

| Tool | Main responsibility |
|---|---|
| Read | Read repository file contents |
| Write | Create new files |
| Edit | Apply exact-match file edits |
| Glob | Discover files by pattern |
| Grep | Search text within files |

#### Read

Reads file contents from the configured workspace.

It participates in snapshot tracking so later file operations can detect stale file state.

#### Write

Creates new files and uses an atomic creation approach.

It is registered internally but is not currently exposed to the CrewAI agent.

#### Edit

Applies an exact-match edit and requires an earlier read snapshot.

It checks for stale file changes and requires an unambiguous matching occurrence.

It is registered internally but is not currently exposed to the CrewAI agent.

#### Glob

Discovers repository files using file patterns.

It applies workspace restrictions and common directory exclusions.

#### Grep

Searches repository files for text patterns.

Implemented capabilities include:

- Configurable file patterns.
- Case-sensitive and case-insensitive search.
- Matching line numbers.
- Configurable result limits.
- Workspace restrictions.
- Excluded directory handling.
- File-size limits.

The current implementation uses Python file reading rather than an external ripgrep process.

### 4.8 File Snapshot Tracking

The Read and Edit/Write tool implementations share snapshot-tracking infrastructure through the tool factory.

The purpose is to reduce the risk of operating on outdated file contents.

The Edit operation checks whether the file still matches its recorded snapshot before applying a change.

This is a foundation for safer future editing workflows. It is not a substitute for a complete permission engine or transaction system.

## 5. Current Agent Tool Access

The CrewAI adapter currently exposes the following tools:

```python
READ_ONLY_TOOLS = ("read", "glob", "grep")
```

Therefore, the agent has access to:

1. Read
2. Glob
3. Grep

It does not receive Write or Edit.

This distinction is important because tool registration and agent authorization are separate responsibilities.

## 6. Execution Lifecycle

The current execution lifecycle is:

```mermaid
sequenceDiagram
    actor User
    participant CLI
    participant Config
    participant Factory as Tool Factory
    participant Crew as CrewAI
    participant Agent
    participant Registry
    participant Workspace

    User->>CLI: Submit natural-language prompt
    CLI->>Config: Load settings
    Config-->>CLI: Workspace configuration
    CLI->>Factory: Create tool registry
    Factory-->>CLI: Registered tools
    CLI->>Crew: Create repository Crew
    Crew->>Agent: Configure analysis task
    CLI->>Crew: kickoff()
    Crew->>Agent: Execute task
    Agent->>Registry: Request Read / Glob / Grep
    Registry->>Workspace: Inspect repository
    Workspace-->>Registry: File information
    Registry-->>Agent: Tool result
    Agent-->>Crew: Analysis response
    Crew-->>CLI: Final result
    CLI-->>User: Display analysis
```

## 7. Error Handling

The current CLI handles:

- Keyboard interruption.
- Value errors.
- Operating-system errors.
- Runtime errors.
- Import errors.

The CLI displays an error message and returns a non-zero exit status when a handled execution failure occurs.

Tool-level failures are represented using structured tool results.

## 8. Technology and Design Decisions

| Design area | Current decision |
|---|---|
| Agent framework | CrewAI |
| CLI framework | Typer |
| Terminal output | Rich |
| Data validation | Pydantic |
| Settings management | Pydantic Settings |
| Language model | OpenAI through CrewAI |
| Tool execution | Centralized registry |
| Tool integration | CrewAI adapter |
| File discovery | Python filesystem operations |
| Text search | Python-based Grep |
| Testing | pytest |
| Code quality | Ruff |

## 9. Current Architectural Limitations

The current architecture does not yet implement:

- A complete autonomous coding loop.
- Agent-authorized Write and Edit operations.
- Persistent shell execution.
- Command approval and execution policies.
- Container-based execution sandbox.
- Interactive streaming terminal interface.
- JSON-RPC or MCP interfaces.
- Persistent session checkpoints.
- Automated test execution by the agent.
- Multi-provider routing and automatic failover.
- Full context compaction and repository indexing.

These are potential future extensions, not existing capabilities.

## 10. Future Architecture Evolution

The architecture can evolve toward the following components:

1. **Policy Engine:** Centralized authorization and permission enforcement.
2. **Execution Runtime:** Controlled command execution.
3. **Context Engine:** Token accounting and repository context management.
4. **Session Manager:** Persistent execution state and checkpoints.
5. **Interface Layer:** Interactive TUI and machine-readable interfaces.
6. **Verification Engine:** Automated linting, testing, and result validation.
7. **Provider Routing:** Multiple LLM providers and model selection.
8. **Security Layer:** Stronger isolation, secret redaction, and prompt-injection defenses.

Future extensions should preserve the separation between tool registration, agent access, and permission enforcement.

## 11. Conclusion

FORGE currently establishes a modular foundation for an agentic software engineering assistant.

Its implemented vertical slice demonstrates CLI-based task submission, CrewAI orchestration, language-model integration, centralized repository tools, typed validation, and read-only codebase analysis.

The architecture intentionally separates existing functionality from planned capabilities so future development can proceed without misrepresenting the system's current state.
