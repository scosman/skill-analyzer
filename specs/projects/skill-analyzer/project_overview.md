---
status: complete
---

# Skill Analyzer CLI

A CLI tool for analyzing and validating Agent Skills — a format for passing information to AI agents (https://agentskills.io).

## Goals

- **Packaged as a uv tool**: installable via `uv add tool .`, runnable as `analyze_skill PATH` or `uv run analyze_skill PATH`.
- **Python CLI** using uv for project/dependency management. Python 3.13+.

## Validation Actions

The tool performs the following checks on a skill directory:

### 1. SKILL.md Presence
- Ensures a `SKILL.md` file exists at the root of the skill directory.

### 2. Directory Structure Validation
- Only immediate subfolders allowed at root are: `scripts/`, `references/`, `assets/` (per the Agent Skills spec). These are optional, but no other folders are permitted at the root level.
- Nested folders within these three are allowed.

### 3. Link Analysis
Iterates all markdown files (SKILL.md at root, and all nested markdown files) and finds all file links in two formats:
- **Proper markdown links**: `[link text](references/asdf.md)`
- **Inline links**: bare paths starting with `references/`, `assets/`, `scripts/`, `./references/`, `./assets/`, `./scripts/`

Performs three checks:

#### 3a. Orphan Detection
- Checks that every markdown file is reachable via a graph walk starting from `SKILL.md`, following links (unlimited depth).
- Handles circular links without infinite loops (tracks visited nodes).
- A group of files that reference each other but can't be traced back to `SKILL.md` is still considered orphaned.

#### 3b. Link Root-Relativity
- All links must be from the skill root, not relative to the current file. For example, `references/asdf.md` linking to `references/2.md` must use `references/2.md`, not `2.md` or `./2.md`.

#### 3c. Broken Link Detection
- Checks that all links point to files that actually exist on disk.

## Development Requirements

- **Testing**: pytest test suite
- **Linting & Formatting**:
  - `ty` for type checking
  - `ruff format --check` for formatting
  - `ruff check` for linting
- **README**: Explains what the tool is, how to install, how to use.
