---
status: draft
---

# Implementation Plan: Skill Analyzer CLI

## Phases

- [x] Phase 1: Core CLI and all validation checks
  - Set up package structure (`skill_analyzer/` with `__init__.py`, `cli.py`, `analyzer.py`, `link_parser.py`, `checks.py`)
  - Update `pyproject.toml` with console script entry point, build system, dev dependencies
  - Implement all five checks and the link parser
  - Implement CLI with argument parsing, output formatting, exit codes
  - Wire everything through the analyzer orchestrator

- [x] Phase 2: Tests, linting config, and README
  - Create test fixtures (sample skill directories for each scenario)
  - Write unit tests for checks and link parser
  - Write CLI integration tests
  - Configure ruff in pyproject.toml
  - Verify ty, ruff format, ruff check all pass
  - Write README (what it is, install, usage)
