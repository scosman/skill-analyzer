---
status: draft
---

# Functional Spec: Skill Analyzer CLI

## Overview

A CLI tool that validates Agent Skills directories against the [Agent Skills specification](https://agentskills.io/specification). It checks structure, link integrity, and reachability of all markdown files.

## CLI Interface

### Command

```
analyze_skill <PATH>
```

- `PATH`: path to a skill directory (required positional argument).
- If `PATH` is omitted, print usage and exit with code 2.
- If `PATH` doesn't exist or isn't a directory, print an error and exit with code 2.

### Exit Codes

| Code | Meaning |
|------|---------|
| 0    | All checks passed |
| 1    | One or more checks failed |
| 2    | Usage error (bad arguments, missing path, path not a directory) |

### Output Format

Print results grouped by check. Each check prints a header, then either "passed" or a list of specific issues. Summary line at the end.

Example (all pass):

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

──────────────────────────
Result: All 5 checks passed ✓
```

Example (failures):

```
Checking: SKILL.md exists
  ✓ SKILL.md found

Checking: Directory structure
  ✗ Unexpected directories at root: utils/, lib/

Checking: Orphan detection
  ✗ Orphaned markdown files (not reachable from SKILL.md):
    - references/unused.md

Checking: Link targets exist
  ✗ Broken links:
    - SKILL.md → references/missing.md (file not found)

Checking: Links are root-relative
  ✗ Non-root-relative links:
    - references/guide.md → setup.md (should be references/setup.md)

──────────────────────────
Result: 3 of 5 checks failed ✗
```

## Checks

All checks run regardless of earlier failures (no short-circuiting), so the user sees all issues at once. Exception: if `SKILL.md` doesn't exist, skip link analysis checks (3a-3c) since they depend on the graph walk starting from `SKILL.md`.

### Check 1: SKILL.md Exists

- Look for a file named exactly `SKILL.md` at the root of `PATH`.
- Case-sensitive match.

### Check 2: Directory Structure

- Scan immediate children of `PATH` that are directories.
- Allowed directory names: `scripts`, `references`, `assets`.
- Any other directory name is a failure. List all unexpected directories.
- Loose files at root (besides `SKILL.md`) are not checked — the spec allows them.

### Check 3: Link Analysis

Scans all markdown files (`.md` extension) in the skill directory tree. Extracts file links from each.

#### Link Extraction

Two link formats are recognized:

1. **Markdown links**: `[any text](target)` — extract `target`. Filter out:
   - URLs (starts with `http://`, `https://`, `mailto:`)
   - Anchor-only links (starts with `#`)
   - Strip anchor fragments from file links (e.g. `references/foo.md#section` → `references/foo.md`)

2. **Inline path references**: bare paths on a line that start with one of these prefixes:
   - `references/`, `assets/`, `scripts/`
   - `./references/`, `./assets/`, `./scripts/`
   - Normalize `./` prefix away (e.g. `./references/foo.md` → `references/foo.md`).
   - These may appear mid-line (e.g., in a sentence), not only as standalone lines.

#### Check 3a: Orphan Detection

- Build a directed graph: nodes are all `.md` files in the skill tree (paths relative to skill root). Edges are file links from one markdown file to another markdown file.
- Walk the graph starting from `SKILL.md`, following outgoing links. Track visited nodes to handle cycles.
- Any `.md` file not visited is an orphan. Report all orphans.

#### Check 3b: Root-Relative Links

- Every extracted file link must be relative to the skill root directory, not relative to the file containing the link.
- A link is considered non-root-relative if:
  - It does not start with `references/`, `assets/`, or `scripts/` (after `./` normalization).
  - Exception: links from `SKILL.md` to files like `SKILL.md` → `references/foo.md` are inherently root-relative since `SKILL.md` is at the root. The check still applies uniformly — the rule is the same regardless of which file contains the link.
- Report the source file and the problematic link.

#### Check 3c: Broken Link Detection

- For each extracted file link (from any markdown file), check that the target file exists on disk (resolved relative to the skill root).
- Report the source file and the broken link target.

## Out of Scope

- **Frontmatter validation**: not checking SKILL.md YAML frontmatter fields (name, description, etc.).
- **Content quality**: not linting markdown prose or checking description length.
- **External URL checking**: not verifying that HTTP links resolve.
- **File permission checks**: not checking that scripts are executable.
- **Recursive skill detection**: the tool analyzes one directory, not a tree of skills.
