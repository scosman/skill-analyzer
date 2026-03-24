---
status: complete
---

# Architecture: Ignore Orphan Path Option

This is a small feature touching three existing modules. No new modules or dependencies needed. Single architecture doc is sufficient.

## Changes by Module

### `cli.py`

Add argument to the existing `ArgumentParser`:

```python
parser.add_argument(
    "--ignore-orphan-path",
    action="append",
    default=[],
    metavar="PATTERN",
    help="Glob pattern for markdown paths to exclude from orphan detection (repeatable)",
)
```

Pass the list to `analyze()`:

```python
result = analyze(skill_path, ignore_orphan_patterns=args.ignore_orphan_path)
```

`argparse` with `action="append"` and `default=[]` gives us a `list[str]` — empty when no flags provided, one entry per flag otherwise.

### `analyzer.py`

Update `analyze()` signature:

```python
def analyze(skill_path: Path, ignore_orphan_patterns: list[str] | None = None) -> AnalysisResult:
```

Pass patterns through to `check_orphans`:

```python
result.results.append(check_orphans(md_files, md_link_graph, ignore_patterns=ignore_orphan_patterns))
```

No other changes. The analyzer remains the orchestrator; filtering logic lives in the check.

### `checks.py`

Update `check_orphans` signature:

```python
def check_orphans(
    markdown_files: list[str],
    link_graph: dict[str, list[str]],
    ignore_patterns: list[str] | None = None,
) -> CheckResult:
```

After computing orphans via the existing DFS, filter:

```python
import fnmatch

def _normalize_pattern(pattern: str) -> str:
    """Strip leading ./ and / from a pattern."""
    if pattern.startswith("./"):
        pattern = pattern[2:]
    if pattern.startswith("/"):
        pattern = pattern[1:]
    return pattern

# In check_orphans, after computing orphans:
if ignore_patterns:
    normalized = [_normalize_pattern(p) for p in ignore_patterns]
    orphans = [o for o in orphans if not any(fnmatch.fnmatch(o, pat) for pat in normalized)]
```

Key design decisions:
- Graph walk is unchanged — ignored files still serve as link targets during DFS traversal, so they can bridge to other reachable files.
- Filtering happens only on the final orphan list, after the walk completes.
- `_normalize_pattern` is a module-level helper (private), not a method on a class.

## Testing Strategy

Using existing pytest setup. Add tests in the existing test files.

### Unit tests for `check_orphans` with ignore patterns

1. **No patterns** — existing behavior unchanged (regression).
2. **Pattern matches all orphans** — check passes.
3. **Pattern matches some orphans** — check fails with only non-matching orphans.
4. **Pattern matches no orphans** — check fails with all orphans (same as no patterns).
5. **Multiple patterns** — both applied, union of matches filtered.
6. **Pattern normalization** — leading `./` and `/` stripped before matching.
7. **Ignored files still traversed** — file matching ignore pattern is a link stepping stone; files it links to are still reachable (not orphaned).

### CLI integration tests

1. **Flag not provided** — existing behavior unchanged.
2. **Single `--ignore-orphan-path` flag** — orphan filtered from output.
3. **Multiple `--ignore-orphan-path` flags** — all patterns applied.
4. **Flag with no matching files** — no effect on output.

### `_normalize_pattern` unit tests

1. `"./references/foo/*"` → `"references/foo/*"`
2. `"/references/foo/*"` → `"references/foo/*"`
3. `"references/foo/*"` → `"references/foo/*"` (no-op)
