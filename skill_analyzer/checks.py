import fnmatch
from dataclasses import dataclass, field
from pathlib import Path

ALLOWED_DIRS = frozenset(["scripts", "references", "assets"])


@dataclass
class CheckResult:
    name: str
    passed: bool
    issues: list[str] = field(default_factory=list)


@dataclass
class AnalysisResult:
    results: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    @property
    def passed_count(self) -> int:
        return sum(1 for r in self.results if r.passed)

    @property
    def failed_count(self) -> int:
        return sum(1 for r in self.results if not r.passed)


def _normalize_pattern(pattern: str) -> str:
    while True:
        if pattern.startswith("./"):
            pattern = pattern[2:]
        elif pattern.startswith("/"):
            pattern = pattern[1:]
        else:
            break
    return pattern


def check_skill_md_exists(skill_path: Path) -> CheckResult:
    skill_md = skill_path / "SKILL.md"
    if skill_md.exists() and skill_md.is_file():
        return CheckResult(name="SKILL.md exists", passed=True)
    return CheckResult(name="SKILL.md exists", passed=False, issues=["SKILL.md not found at root"])


def check_directory_structure(skill_path: Path) -> CheckResult:
    unexpected = []
    for item in skill_path.iterdir():
        if item.is_dir() and item.name not in ALLOWED_DIRS:
            unexpected.append(f"{item.name}/")
    if unexpected:
        return CheckResult(
            name="Directory structure",
            passed=False,
            issues=[f"Unexpected directories at root: {', '.join(sorted(unexpected))}"],
        )
    return CheckResult(name="Directory structure", passed=True)


def check_orphans(
    markdown_files: list[str], link_graph: dict[str, list[str]], ignore_patterns: list[str] | None = None
) -> CheckResult:
    visited = set()
    stack = ["SKILL.md"]
    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        for target in link_graph.get(current, []):
            if target not in visited and target in markdown_files:
                stack.append(target)
    orphans = sorted(set(markdown_files) - visited)
    if ignore_patterns:
        normalized = [_normalize_pattern(p) for p in ignore_patterns]
        orphans = [o for o in orphans if not any(fnmatch.fnmatch(o, pat) for pat in normalized)]
    if orphans:
        issues = ["Orphaned markdown files (not reachable from SKILL.md):"]
        issues.extend(f"- {o}" for o in orphans)
        return CheckResult(name="Orphan detection", passed=False, issues=issues)
    return CheckResult(name="Orphan detection", passed=True)


def check_broken_links(skill_path: Path, all_links: dict[str, list[str]]) -> CheckResult:
    broken = []
    for source, targets in all_links.items():
        for target in targets:
            target_path = skill_path / target
            if not target_path.exists():
                broken.append(f"{source} → {target} (file not found)")
    if broken:
        issues = ["Broken links:"]
        issues.extend(f"- {b}" for b in broken)
        return CheckResult(name="Link targets exist", passed=False, issues=issues)
    return CheckResult(name="Link targets exist", passed=True)


def check_root_relative_links(all_links: dict[str, list[str]]) -> CheckResult:
    non_root_relative = []
    valid_prefixes = ("references/", "assets/", "scripts/")
    for source, targets in all_links.items():
        for target in targets:
            normalized = target.lstrip("./")
            if not normalized.startswith(valid_prefixes):
                expected = f"references/{normalized}"
                for dir_name in ("assets", "scripts"):
                    marker = f"/{dir_name}/"
                    if marker in normalized:
                        idx = normalized.index(marker) + 1
                        expected = normalized[idx:]
                        break
                non_root_relative.append(f"{source} → {target} (should be {expected})")
    if non_root_relative:
        issues = ["Non-root-relative links:"]
        issues.extend(f"- {n}" for n in non_root_relative)
        return CheckResult(name="Links are root-relative", passed=False, issues=issues)
    return CheckResult(name="Links are root-relative", passed=True)
