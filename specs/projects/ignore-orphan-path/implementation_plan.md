---
status: complete
---

# Implementation Plan: Ignore Orphan Path Option

## Phases

- [ ] Phase 1: Add `--ignore-orphan-path` option and tests
  - Add `_normalize_pattern` helper and filtering logic to `check_orphans` in `checks.py`
  - Thread `ignore_orphan_patterns` parameter through `analyzer.py`
  - Add `--ignore-orphan-path` CLI argument in `cli.py`
  - Update README usage section
  - Add unit tests for `check_orphans` with ignore patterns
  - Add unit tests for `_normalize_pattern`
  - Add CLI integration tests for the new flag
  - Verify all existing tests still pass
