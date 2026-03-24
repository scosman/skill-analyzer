---
status: complete
---

# Phase 2: Tests, Fixtures, and README

## Overview

Add comprehensive test coverage for all modules using pytest, create test fixtures representing various skill directory scenarios, and write a README documenting the tool.

## Steps

1. **Create test fixtures in `tests/fixtures/`**:
   - `valid_skill/` - Complete skill passing all checks
   - `missing_skill_md/` - No SKILL.md file
   - `bad_dirs/` - Has unexpected directories at root (utils/, lib/)
   - `orphaned_files/` - Has markdown files not reachable from SKILL.md
   - `broken_links/` - Links to non-existent files
   - `non_root_relative_links/` - Links using relative paths (../file.md)
   - `circular_links/` - Has cycles but all reachable from SKILL.md

2. **Write `tests/__init__.py`** - Empty init file

3. **Write `tests/test_link_parser.py`**:
   - `test_find_markdown_files()` - finds all .md files recursively
   - `test_extract_links_markdown_links()` - basic `[text](target)` extraction
   - `test_extract_links_filters_urls()` - excludes http/https/mailto
   - `test_extract_links_filters_anchors()` - excludes #anchor-only links
   - `test_extract_links_strips_anchors()` - `file.md#section` → `file.md`
   - `test_extract_links_normalizes_dot_slash()` - `./references/x.md` → `references/x.md`
   - `test_extract_links_inline_paths()` - bare `references/foo.md` extraction
   - `test_extract_links_deduplicates()` - same link appears once

4. **Write `tests/test_checks.py`**:
   - `test_check_skill_md_exists_pass()` - SKILL.md present
   - `test_check_skill_md_exists_fail()` - SKILL.md missing
   - `test_check_directory_structure_pass()` - only allowed dirs
   - `test_check_directory_structure_fail()` - unexpected dirs
   - `test_check_directory_structure_nested_pass()` - nested dirs under allowed
   - `test_check_orphans_all_reachable()` - no orphans
   - `test_check_orphans_has_orphans()` - orphaned files detected
   - `test_check_orphans_circular_reachable()` - cycles handled correctly
   - `test_check_broken_links_all_exist()` - no broken links
   - `test_check_broken_links_has_broken()` - broken links detected
   - `test_check_root_relative_all_valid()` - all root-relative
   - `test_check_root_relative_has_relative()` - non-root-relative detected

5. **Write `tests/test_cli.py`**:
   - `test_cli_all_pass()` - valid_skill fixture, exit 0
   - `test_cli_failures()` - bad fixture, exit 1
   - `test_cli_missing_path()` - no argument, exit 2
   - `test_cli_nonexistent_path()` - path doesn't exist, exit 2
   - `test_cli_path_is_file()` - path is file not dir, exit 2

6. **Run linting**: `ruff format . && ruff check . --fix && ty check`

7. **Run tests**: `pytest -v`

8. **Write `README.md`**:
   - What it is (CLI tool validating Agent Skills directories)
   - Installation (`uv tool install .`)
   - Usage (`analyze_skill <PATH>`)
   - Exit codes table
   - Checks description
