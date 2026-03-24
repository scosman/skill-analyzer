# Skill Analyzer CLI

A CLI tool that validates Agent Skills directories against the [Agent Skills specification](https://agentskills.io/specification). It checks structure, link integrity, and reachability of all markdown files.

## Installation and Usage

```bash
uv tool install .
analyze_skill <PATH_TO_SKILL.md>
```

Or for development:

```bash
uv sync
uv run analyze_skill  <PATH_TO_SKILL.md>
```

### Options

| Option | Description |
|--------|-------------|
| `--ignore-orphan-path PATTERN` | Glob pattern for markdown paths to exclude from orphan detection (repeatable) |

Example:
```bash
analyze_skill ./my-skill --ignore-orphan-path "references/legacy/*" --ignore-orphan-path "references/drafts/*"
```

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | All checks passed |
| 1 | One or more checks failed |
| 2 | Usage error (bad arguments, missing path, path not a directory) |

## Checks

The tool runs 5 validation checks:

1. **SKILL.md exists** - Verifies a file named `SKILL.md` exists at the root
2. **Directory structure** - Ensures only allowed directories (`scripts/`, `references/`, `assets/`) exist at root level
3. **Orphan detection** - Finds markdown files not reachable from SKILL.md via links
4. **Link targets exist** - Detects broken links to non-existent files
5. **Links are root-relative** - Flags non-root-relative links (e.g., `../file.md` or `./file.md`)

## Example Output

All checks passing:

```
Checking: SKILL.md exists
  ✓ SKILL.md found

Checking: Directory structure
  ✓ No unexpected directories

Checking: Orphan detection
  ✓ All markdown files reachable from SKILL.md

Checking: Link targets exist
  ✓ All links resolve

Checking: Links are root-relative
  ✓ All links use root-relative paths

─────────────────────────
Result: All 5 checks passed ✓
```

With failures:

```
Checking: SKILL.md exists
  ✓ SKILL.md found

Checking: Directory structure
  ✗ Unexpected directories at root: utils/, lib/

Checking: Orphan detection
  ✗ Orphaned markdown files (not reachable from SKILL.md):
    - references/unused.md

─────────────────────────
Result: 2 of 5 checks failed ✗
```

## Development

Run tests:

```bash
uv run pytest -v
```

Run linting:

```bash
ruff format . && ruff check . --fix && ty check
```
