---
status: draft
---

# Architecture: Skill Analyzer CLI

## Module Structure

```
skill_analyzer/
├── __init__.py
├── cli.py              # Entry point, argument parsing, output formatting
├── analyzer.py         # Orchestrates checks, collects results
├── link_parser.py      # Markdown link extraction
└── checks.py           # Individual check implementations
```

Single package, four modules. No subpackages needed at this scale.

## Data Model

### CheckResult

Represents the outcome of a single check.

```python
@dataclass
class CheckResult:
    name: str           # e.g. "SKILL.md exists"
    passed: bool
    issues: list[str]   # empty if passed; specific issue strings if failed
```

### AnalysisResult

Aggregates all check results.

```python
@dataclass
class AnalysisResult:
    results: list[CheckResult]

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    @property
    def passed_count(self) -> int:
        return sum(1 for r in self.results if r.passed)

    @property
    def failed_count(self) -> int:
        return sum(1 for r in self.results if not r.passed)
```

## Module Details

### `cli.py` — Entry Point

Responsibilities:
- Parse CLI arguments using `argparse`.
- Validate that `PATH` exists and is a directory.
- Call `analyzer.analyze(path)` to get an `AnalysisResult`.
- Format and print results to stdout.
- Return appropriate exit code (0, 1, or 2).

```python
def main() -> None:
    """Entry point registered as console_script 'analyze_skill'."""
```

Output formatting lives here, not in the analyzer. The analyzer returns structured data; the CLI decides how to present it.

### `analyzer.py` — Orchestrator

Responsibilities:
- Run all checks in order, collecting `CheckResult` objects.
- Determine which checks to skip (e.g., skip link checks if SKILL.md missing).
- Return an `AnalysisResult`.

```python
def analyze(skill_path: Path) -> AnalysisResult:
    """Run all validation checks on a skill directory."""
```

Flow:
1. Run `check_skill_md_exists()`
2. Run `check_directory_structure()`
3. If SKILL.md exists:
   a. Parse all markdown files for links via `link_parser`
   b. Run `check_orphans()`
   c. Run `check_broken_links()`
   d. Run `check_root_relative_links()`
4. Return `AnalysisResult`

### `link_parser.py` — Markdown Link Extraction

Responsibilities:
- Find all `.md` files in the skill directory tree.
- Extract links from a single markdown file.
- Normalize links (strip `./` prefix, strip `#` anchors).

```python
def find_markdown_files(skill_path: Path) -> list[Path]:
    """Find all .md files recursively. Returns paths relative to skill_path."""

def extract_links(content: str) -> list[str]:
    """Extract file links from markdown content.

    Finds:
    1. Markdown links [text](target) — excludes URLs and anchor-only links.
    2. Inline path references starting with references/, assets/, scripts/
       (with optional ./ prefix).

    Returns normalized paths (no ./ prefix, no #anchor fragments).
    """
```

Regex patterns:

1. **Markdown links**: `\[([^\]]*)\]\(([^)]+)\)` — capture group 2 is the target. Filter out targets starting with `http://`, `https://`, `mailto:`, or `#`.

2. **Inline path references**: `(?:\.\/)?(?:references|assets|scripts)\/[^\s\)>\]]+` — matches bare paths. Must avoid matching inside already-captured markdown link syntax to prevent duplicates. Run this pattern on text outside of markdown link targets, or deduplicate results.

Deduplication approach: extract markdown links first, then run inline pattern on the full text, then deduplicate. A link found as both `[text](references/foo.md)` and bare `references/foo.md` should appear once. Per-file deduplication by target path is fine.

Normalization:
- Strip leading `./`
- Strip `#` and everything after it (anchor fragments)

### `checks.py` — Check Implementations

Each check is a pure function taking the skill path and/or parsed data, returning a `CheckResult`.

```python
def check_skill_md_exists(skill_path: Path) -> CheckResult:
    """Check that SKILL.md exists at root."""

def check_directory_structure(skill_path: Path) -> CheckResult:
    """Check that only allowed directories exist at root level."""

def check_orphans(
    markdown_files: list[str],
    link_graph: dict[str, list[str]],
) -> CheckResult:
    """Check all markdown files are reachable from SKILL.md."""

def check_broken_links(
    skill_path: Path,
    all_links: dict[str, list[str]],
) -> CheckResult:
    """Check all link targets exist on disk."""

def check_root_relative_links(
    all_links: dict[str, list[str]],
) -> CheckResult:
    """Check all links use root-relative paths."""
```

**Orphan detection algorithm:**
- `link_graph`: maps each markdown file (relative path) to its list of link targets (that are also markdown files).
- BFS/DFS from `"SKILL.md"`. Track visited set. After traversal, any markdown file not in visited set is orphaned.

**Root-relative check:**
- A link is root-relative if it starts with `references/`, `assets/`, or `scripts/`. Links from SKILL.md to other root-level files (rare) are inherently fine.
- Any link that doesn't match these prefixes (e.g., `2.md`, `./2.md`, `../foo.md`) is flagged.

**Broken link check:**
- For each `(source_file, target_path)`, check `(skill_path / target_path).exists()`.

## Package Configuration

### pyproject.toml

```toml
[project]
name = "skill-analyzer"
version = "0.1.0"
description = "Validate Agent Skills directories against the Agent Skills specification"
readme = "README.md"
requires-python = ">=3.13"
dependencies = []

[project.scripts]
analyze_skill = "skill_analyzer.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[dependency-groups]
dev = ["pytest>=8", "ruff>=0.11", "ty>=0.0.1a7"]
```

No runtime dependencies. The tool uses only the standard library (`argparse`, `pathlib`, `re`, `dataclasses`).

Dev dependencies: pytest, ruff, ty.

### Console script

The `[project.scripts]` entry registers `analyze_skill` as a CLI command. After `uv tool install .` or `uv pip install -e .`, the user can run `analyze_skill PATH`.

## Error Handling

- **Bad CLI arguments**: argparse handles missing args. Custom validation for path existence/is-directory. Exit code 2.
- **File I/O errors**: if a markdown file can't be read (permissions, encoding), skip it with a warning printed to stderr. Don't fail the whole analysis.
- **No exceptions bubble to user**: `cli.py` wraps the top level in a try/except for unexpected errors, prints a clean message, exits with code 2.

## Testing Strategy

### Framework

pytest. No additional test dependencies needed.

### Test Structure

```
tests/
├── __init__.py
├── fixtures/            # Sample skill directories
│   ├── valid_skill/     # Passes all checks
│   ├── missing_skill_md/
│   ├── bad_dirs/
│   ├── orphaned_files/
│   ├── broken_links/
│   ├── non_root_relative_links/
│   └── circular_links/  # Has cycles but all reachable from SKILL.md
├── test_checks.py       # Unit tests for each check function
├── test_link_parser.py  # Unit tests for link extraction
└── test_cli.py          # Integration tests via subprocess or cli.main()
```

### Fixture approach

Each fixture is a real directory with the minimal files needed to test a scenario. Created as static files in the repo, not dynamically generated.

### Key test cases

- **SKILL.md check**: present, missing
- **Directory structure**: clean, one bad dir, multiple bad dirs, nested dirs under allowed folders (should pass)
- **Link extraction**: markdown links, inline links, URLs filtered, anchors stripped, `./` normalization, deduplication
- **Orphan detection**: all reachable, one orphan, orphan group (A↔B but not reachable from SKILL.md), circular links that are reachable
- **Broken links**: all exist, one missing, link to directory instead of file
- **Root-relative**: all root-relative, relative link from nested file
- **CLI integration**: full pass, full fail, missing path argument, nonexistent path, path is a file not directory

### Coverage

Aim for full coverage of check logic and link parsing. CLI output formatting is tested via integration tests checking stdout content and exit codes.

## Linting & Formatting Configuration

### ruff

Configure in `pyproject.toml`:

```toml
[tool.ruff]
target-version = "py313"
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP"]
```

### ty

No configuration needed. Run as `ty check` from project root.

### Check commands

```bash
ruff format --check .
ruff check .
ty check
pytest
```
