import sys
from pathlib import Path

from . import link_parser
from .checks import (
    AnalysisResult,
    check_broken_links,
    check_directory_structure,
    check_orphans,
    check_root_relative_links,
    check_skill_md_exists,
)


def analyze(skill_path: Path, ignore_orphan_patterns: list[str] | None = None) -> AnalysisResult:
    result = AnalysisResult()

    skill_md_check = check_skill_md_exists(skill_path)
    result.results.append(skill_md_check)

    dir_check = check_directory_structure(skill_path)
    result.results.append(dir_check)

    if skill_md_check.passed:
        md_files = find_markdown_files(skill_path)
        all_links = extract_all_links(skill_path, md_files)
        md_link_graph = build_markdown_link_graph(md_files, all_links)

        result.results.append(check_orphans(md_files, md_link_graph, ignore_patterns=ignore_orphan_patterns))
        result.results.append(check_broken_links(skill_path, all_links))
        result.results.append(check_root_relative_links(all_links))

    return result


def find_markdown_files(skill_path: Path) -> list[str]:
    files = link_parser.find_markdown_files(skill_path)
    return [str(f.relative_to(skill_path)) for f in files]


def extract_all_links(skill_path: Path, md_files: list[str]) -> dict[str, list[str]]:
    all_links: dict[str, list[str]] = {}
    for rel_path in md_files:
        full_path = skill_path / rel_path
        try:
            content = full_path.read_text(encoding="utf-8")
            links = link_parser.extract_links(content)
            all_links[rel_path] = links
        except (OSError, UnicodeDecodeError):
            print(f"Warning: Could not read {rel_path}", file=sys.stderr)
            continue
    return all_links


def build_markdown_link_graph(md_files: list[str], all_links: dict[str, list[str]]) -> dict[str, list[str]]:
    md_set = set(md_files)
    graph: dict[str, list[str]] = {}
    for source, targets in all_links.items():
        md_targets = [t for t in targets if t in md_set]
        graph[source] = md_targets
    return graph
