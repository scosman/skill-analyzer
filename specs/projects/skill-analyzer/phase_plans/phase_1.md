---
status: complete
---

# Phase 1: Core CLI and all validation checks

## Overview

Implement the full skill analyzer CLI with all five validation checks. This includes the package structure, CLI entry point, analyzer orchestrator, link parser, and check implementations.

## Steps

### 1. Create package structure

Create `skill_analyzer/` directory with:
- `__init__.py` - package init (empty or version)
- `cli.py` - entry point, argument parsing, output formatting
- `analyzer.py` - orchestrates checks, collects results
- `link_parser.py` - markdown link extraction
- `checks.py` - individual check implementations

### 2. Update `pyproject.toml`

Add:
- Build system: `hatchling`
- Console script entry point: `analyze_skill = "skill_analyzer.cli:main"`
- Update description
- Ruff configuration

```toml
[project.scripts]
analyze_skill = "skill_analyzer.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.ruff]
target-version = "py313"
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP"]
```

### 3. Implement `checks.py` - Check implementations

```python
from dataclasses import dataclass
from pathlib import Path

@dataclass
class CheckResult:
    name: str
    passed: bool
    issues: list[str]

ALLOWED_DIRS = frozenset(["scripts", "references", "assets"])

def check_skill_md_exists(skill_path: Path) -> CheckResult:
    ...

def check_directory_structure(skill_path: Path) -> CheckResult:
    ...

def check_orphans(markdown_files: list[str], link_graph: dict[str, list[str]]) -> CheckResult:
    ...

def check_broken_links(skill_path: Path, all_links: dict[str, list[str]]) -> CheckResult:
    ...

def check_root_relative_links(all_links: dict[str, list[str]]) -> CheckResult:
    ...
```

### 4. Implement `link_parser.py` - Link extraction

```python
from pathlib import Path
import re

def find_markdown_files(skill_path: Path) -> list[Path]:
    """Find all .md files recursively. Returns paths relative to skill_path."""

def extract_links(content: str) -> list[str]:
    """Extract file links from markdown content."""
```

Key patterns:
- Markdown links: `\[([^\]]*)\]\(([^)]+)\)`
- Inline paths: `(?:\.\/)?(?:references|assets|scripts)\/[^\s\)>\]]+`

### 5. Implement `analyzer.py` - Orchestrator

```python
from dataclasses import dataclass
from pathlib import Path
from .checks import CheckResult

@dataclass
class AnalysisResult:
    results: list[CheckResult]
    
    @property
    def passed(self) -> bool: ...
    
    @property
    def passed_count(self) -> int: ...
    
    @property
    def failed_count(self) -> int: ...

def analyze(skill_path: Path) -> AnalysisResult:
    """Run all validation checks on a skill directory."""
```

Flow:
1. Run `check_skill_md_exists()`
2. Run `check_directory_structure()`
3. If SKILL.md exists: parse links, run link checks
4. Return `AnalysisResult`

### 6. Implement `cli.py` - Entry point

```python
import argparse
import sys
from pathlib import Path
from .analyzer import analyze

def main() -> None:
    """Entry point registered as console_script 'analyze_skill'."""
```

Responsibilities:
- Parse `PATH` argument
- Validate path exists and is directory
- Call `analyze()`
- Format output (checkmarks, X marks, separator, summary)
- Return exit codes: 0 (pass), 1 (fail), 2 (usage error)

### 7. Delete `main.py`

Remove the placeholder file.

## Tests

Tests are in Phase 2. For Phase 1, verify manually:
- `analyze_skill --help` shows usage
- `analyze_skill <valid_skill>` passes
- `analyze_skill <missing_skill_md>` fails appropriately
- `analyze_skill` (no args) exits with code 2
- `analyze_skill nonexistent` exits with code 2

## Verification

```bash
ruff format . && ruff check . --fix && ty check
```

All must pass before marking complete.
