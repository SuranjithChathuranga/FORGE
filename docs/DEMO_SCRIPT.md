# FORGE – 10-Minute Project Demonstration Script
**Project:** FORGE – Agentic AI Coding Assistant
**Developer:** Suranjith Chathuranga
**Duration:** 10 minutes
**Repository:** https://github.com/SuranjithChathuranga/FORGE

---

## 1. Introduction – 1 Minute

**Presentation:**

Good morning. Today I am presenting my project, FORGE – Agentic AI Coding Assistant.

FORGE is developed using Python and CrewAI. Its purpose is to assist developers in understanding and analyzing software repositories through natural-language instructions.

The current implementation focuses on repository analysis, validated tools, and safe read-only agent access.

## 2. Project Architecture – 2 Minutes

**Show in VS Code:**

- `src/forge/agents/coding_agent.py`
- `src/forge/orchestrator/crew.py`
- `src/forge/tools/registry.py`
- `src/forge/tools/crewai_adapter.py`
- `src/forge/providers/llm.py`

**Presentation:**

The architecture separates the command-line interface, agent configuration, orchestration, language-model configuration, and tool execution.

CrewAI handles agent orchestration. A centralized tool registry manages the available tools, while a CrewAI adapter exposes approved tools to the agent.

Pydantic is used for input validation.

## 3. Command-Line Demonstration – 2 Minutes

**Open the VS Code terminal.**

Show the CLI help:

```powershell
uv run forge --help
```

Then execute a repository-analysis task:

```powershell
uv run forge -p "Explain this repository"
```

**Presentation:**

The CLI accepts a natural-language task using the prompt option.

The agent processes the task through CrewAI and uses the available repository exploration tools to gather information.

The output demonstrates the current repository-analysis workflow.

**Important:** This demonstration uses the configured OpenAI API and may incur API charges. Confirm the API configuration before running it.

## 4. Tool Implementation – 2 Minutes

**Show these files:**

- `src/forge/tools/read.py`
- `src/forge/tools/glob.py`
- `src/forge/tools/grep.py`
- `src/forge/tools/write.py`
- `src/forge/tools/edit.py`

**Presentation:**

FORGE includes five implemented tools: Read, Write, Edit, Glob, and Grep.

Read retrieves file contents. Glob discovers files using patterns. Grep searches file contents.

Write and Edit are implemented in the internal tool registry, but are not exposed to the CrewAI agent.

This restriction keeps the current agent workflow read-only.

## 5. Testing and Code Quality – 1 Minute

**Run:**

```powershell
uv run pytest tests/unit/ -v
```

Then:

```powershell
uv run ruff check src/forge tests/unit/
```

**Presentation:**

The project includes automated unit tests covering the implemented tools and supporting components.

The latest verified test result was 62 passing tests.

Ruff also completed successfully with no reported issues.

## 6. Security and Limitations – 1 Minute

**Show:**

- `docs/SECURITY.md`
- `docs/ARCHITECTURE.md`

**Presentation:**

Security considerations include workspace-safe path handling, input validation, file snapshot tracking, and restricted agent tool access.

The current implementation is a repository-analysis foundation.

Advanced capabilities such as interactive TUI, JSON-RPC, MCP, persistent shell execution, multi-provider routing, and advanced permission modes remain future improvements.

## 7. Conclusion – 1 Minute

**Presentation:**

In conclusion, FORGE demonstrates how CrewAI can be used to build an Agentic AI Coding Assistant.

The project delivers a working command-line interface, CrewAI orchestration, a centralized tool registry, repository exploration tools, automated tests, and technical documentation.

The architecture provides a foundation for extending the assistant with more advanced coding capabilities in future development.

Thank you.

---

## Demonstration Checklist

- [ ] Open the FORGE project in VS Code.
- [ ] Show the project directory structure.
- [ ] Explain the main architecture components.
- [ ] Run the CLI help command.
- [ ] Run the repository-analysis prompt.
- [ ] Explain the five implemented tools.
- [ ] Show the unit test results.
- [ ] Show the Ruff verification.
- [ ] Explain security considerations and limitations.
- [ ] Show the GitHub repository.

## Repository

https://github.com/SuranjithChathuranga/FORGE

**End of Demonstration Script**