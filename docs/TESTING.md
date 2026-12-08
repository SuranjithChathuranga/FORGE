# FORGE — Testing and Quality Assurance

**Version:** 0.1.0
**Testing framework:** pytest
**Code quality tool:** Ruff
**Python version:** 3.12

## 1. Introduction

This document describes the testing approach used during FORGE development, the available automated tests, the latest recorded verification results, and areas requiring additional validation.

The current testing strategy focuses on unit testing individual components, especially the repository tools and their input-validation behavior.

## 2. Testing Objectives

The testing process aims to:

- Verify individual tool behavior.
- Validate tool argument handling.
- Detect filesystem boundary violations.
- Verify file discovery and text search.
- Test file snapshot and stale-operation protection.
- Detect regressions during development.
- Maintain consistent Python code quality.

## 3. Testing Technology

| Tool | Purpose |
|---|---|
| pytest | Automated test execution |
| pytest-cov | Test coverage measurement |
| Ruff | Python linting and code-quality checks |
| Python 3.12 | Test execution environment |
| uv | Dependency and environment management |

## 4. Test Organization

The automated tests are organized under:

```text
tests/
└── unit/
    ├── test_read_tool.py
    ├── test_write_tool.py
    ├── test_edit_tool.py
    ├── test_glob_tool.py
    ├── test_grep_tool.py
    ├── test_registry.py
    └── ...
```

The filenames above describe the test organization at a high level. The exact test inventory should be checked against the current repository.

## 5. Unit Testing

Unit tests validate individual components without requiring a complete live CrewAI execution.

The test suite covers areas including:

### 5.1 Read Tool

- Reading files from the workspace.
- Handling invalid or unavailable files.
- File access restrictions.
- Snapshot tracking behavior.

### 5.2 Write Tool

- Creating new files.
- Rejecting invalid paths.
- Handling existing files.
- Validating write operations.

### 5.3 Edit Tool

- Applying exact-match edits.
- Handling missing matches.
- Rejecting ambiguous matches.
- Detecting stale file snapshots.
- Validating edit arguments.

### 5.4 Glob Tool

- Discovering files by pattern.
- Applying workspace restrictions.
- Excluding common dependency and cache directories.
- Handling invalid patterns.
- Avoiding external symlink traversal.

### 5.5 Grep Tool

- Searching file contents.
- Reporting matching line numbers.
- Case-sensitive matching.
- Case-insensitive matching.
- File-pattern filtering.
- Handling unmatched searches.
- Rejecting absolute search patterns.
- Rejecting parent-directory traversal.
- Applying result limits.
- Excluding common dependency and cache directories.
- Ignoring external symlinks.

### 5.6 Tool Registry

- Tool registration.
- Tool lookup.
- Argument validation.
- Tool execution.
- Handling invalid tool requests.

## 6. Running the Test Suite

Run all unit tests:

```powershell
uv run pytest tests/unit/ -v
```

Run an individual test module:

```powershell
uv run pytest tests/unit/test_grep_tool.py -v
```

Run tests with coverage reporting:

```powershell
uv run pytest tests/unit/ --cov=forge --cov-report=term-missing
```

Coverage reporting is available through the installed pytest-cov development dependency. No coverage percentage is claimed in this document.

## 7. Static Code Quality

Ruff is used to check Python source files for common code-quality problems.

Run:

```powershell
uv run ruff check src/forge tests/unit/
```

Ruff helps identify:

- Python style violations.
- Unused imports.
- Common programming errors.
- Code-quality issues covered by enabled rules.

Passing Ruff checks does not prove that the application is free from runtime or security defects.

## 8. Latest Recorded Verification Results

The following results were recorded during development on 8 December 2026.

<escape>| Verification | Recorded result |
|---|---|
| Unit test suite | 62 passed |
| Grep tool tests | 10 passed |
| Ruff source and unit-test checks | All checks passed |
| CLI help command | Successful |
| Tool registry initialization | Five tools registered |
| Configuration initialization | Successful |
| Live CrewAI analysis | Executed successfully, with analysis-quality limitations |</escape>

### 8.1 Unit Test Result

Command:

```powershell
uv run pytest tests/unit/ -v
```

Recorded result:

```text
62 passed in 8.36s
```

### 8.2 Grep Test Result

Command:

```powershell
uv run pytest tests/unit/test_grep_tool.py -v
```

Recorded result:

```text
10 passed
```

### 8.3 Ruff Result

Command:

```powershell
uv run ruff check src/forge tests/unit/
```

Recorded result:

```text
All checks passed!
```

These are recorded development results. They should be rerun against the final submitted source tree.

## 9. CLI Verification

The CLI help command was tested:

```powershell
uv run forge --help
```

The command displayed the available prompt and help options.

The following command was also used to verify tool registration:

```powershell
uv run python -c "from forge.tools.factory import create_tool_registry; from pathlib import Path; r = create_tool_registry(Path.cwd()); print(r.list_tools())"
```

The registry reported five tools:

- read
- write
- edit
- glob
- grep

Only Read, Glob, and Grep are currently exposed to the CrewAI agent.

## 10. Live Agent Verification

A live repository-analysis task was executed through the FORGE CLI using CrewAI and the configured OpenAI model.

The execution demonstrated that:

- The CLI can start the agent workflow.
- CrewAI can execute the configured task.
- The agent can inspect repository files using available tools.
- The application can return a structured analysis.

However, the analysis also showed limitations:

- Some requested tool details were omitted.
- A test function was attributed to the wrong test module.
- Not all requested implementation gaps were identified.

Therefore, successful execution does not establish that every generated technical finding is correct.

Improving evidence attribution and analysis completeness remains necessary.

**Cost consideration:** Live model requests may incur API charges.

## 11. Testing Limitations

The current verification results do not establish:

- At least 85% test coverage.
- At least 60% mutation-test score.
- Complete integration-test coverage.
- Cross-platform test success.
- Full prompt-injection resistance.
- Independent security certification.
- Large-repository performance targets.
- Complete cost-limit enforcement.
- Reliability of all generated agent conclusions.

These requirements need additional implementation and evidence before they can be reported as achieved.

## 12. Recommended Additional Tests

Future quality assurance should include:

1. Integration tests for the complete CrewAI workflow.
2. Prompt-injection and adversarial repository-content tests.
3. Filesystem boundary and symlink security tests.
4. Concurrent file-modification tests.
5. Error-handling and cancellation tests.
6. API failure and timeout tests.
7. Cost-limit enforcement tests.
8. Large-repository performance benchmarks.
9. Coverage measurement and improvement.
10. Mutation testing.
11. Cross-platform CI validation.
12. Agent output evidence and attribution evaluation.

## 13. Quality Assurance Workflow

The recommended development verification sequence is:

```mermaid id="u7kxrv"
flowchart TD
    A[Make Code Changes]
    B[Run Ruff]
    C{Lint Passed?}
    D[Fix Code Issues]
    E[Run Unit Tests]
    F{Tests Passed?}
    G[Investigate and Fix Failures]
    H[Run CLI Verification]
    I[Review Changes]
    J[Record Results]

    A --> B
    B --> C
    C -- No --> D
    D --> B
    C -- Yes --> E
    E --> F
    F -- No --> G
    G --> E
    F -- Yes --> H
    H --> I
    I --> J
```

## 14. Conclusion

FORGE has an automated unit-testing foundation and an established static code-quality workflow.

The latest recorded development checks show 62 passing unit tests and successful Ruff validation.

Additional integration, security, performance, coverage, and agent-quality testing is required before the project can claim complete assignment-level verification.
