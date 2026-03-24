---
status: complete
---

# Ignore Orphan Path Option

Add an `--ignore-orphan-path` CLI option to the skill analyzer that accepts glob patterns for paths to exclude from the orphan detection check.

## Problem

Sometimes skills auto-generate files (e.g., `/references/api_docs/*`) where there are many docs, most of which are optional to link to from the main SKILL.md graph. Currently the orphan check flags all of these as orphaned, producing noisy false positives.

## Solution

A new CLI option `--ignore-orphan-path PATTERN` that accepts a glob pattern (e.g., `references/api_docs/*`). Markdown files matching the pattern are excluded from orphan detection — they won't be reported as orphans, even if they aren't reachable from SKILL.md.

The option should be repeatable so multiple patterns can be provided in a single invocation.
