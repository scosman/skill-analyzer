---
status: complete
---

# Functional Spec: Ignore Orphan Path Option

## CLI Interface

New repeatable option:

```
analyze_skill [--ignore-orphan-path PATTERN ...] <PATH>
```

- `--ignore-orphan-path PATTERN` — a glob pattern for markdown file paths to exclude from orphan detection. May be specified multiple times.
- Patterns are matched against root-relative file paths (e.g., `references/api_docs/auth.md`).
- Short form: none (long-form only to keep the CLI explicit).

### Pattern Semantics

- Uses Python `fnmatch` shell-style glob matching.
- `*` matches any characters within a single path segment; `**` is not supported (fnmatch doesn't support it, and single-level wildcards cover the use case).
- Patterns are normalized before matching: leading `./` and `/` are stripped.
- Examples:
  - `references/api_docs/*` — ignores all files directly in `references/api_docs/`
  - `references/generated_*.md` — ignores files matching that name pattern in `references/`

### Scope

- **Only affects orphan detection.** Broken link checks and root-relativity checks still run on all files, including ignored ones.
- Ignored files are still traversed during the graph walk — they can serve as stepping stones to reach other files. The ignore only suppresses reporting them as orphans.

## Behavior

### No patterns provided (default)

Behavior is identical to today. No change to existing output or exit codes.

### Patterns provided, some orphans filtered

If orphan detection would have found orphans, but all of them match ignore patterns, the check passes. If some orphans remain after filtering, the check fails listing only the non-ignored orphans.

### Output

When the orphan check passes because ignored patterns filtered out all orphans, the success message is the same as today:

```
Checking: Orphan detection
  ✓ All markdown files reachable from SKILL.md
```

No special messaging about ignored files — keep it clean.

## Error Handling

- Invalid glob patterns: no validation needed. `fnmatch` accepts any string; patterns that don't match anything simply have no effect.
- Empty string pattern: harmless, matches nothing.

## Out of Scope

- Config file support (e.g., reading patterns from a `.skillrc`). CLI-only for now.
- `**` recursive glob support.
- Applying ignore patterns to other checks (broken links, root-relativity).
