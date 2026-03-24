from pathlib import Path

import pytest

from skill_analyzer.checks import (
    _normalize_pattern,
    check_broken_links,
    check_directory_structure,
    check_orphans,
    check_root_relative_links,
    check_skill_md_exists,
)


class TestCheckSkillMdExists:
    def test_passes_when_skill_md_exists(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill")
        result = check_skill_md_exists(tmp_path)
        assert result.passed
        assert result.name == "SKILL.md exists"

    def test_fails_when_skill_md_missing(self, tmp_path: Path) -> None:
        result = check_skill_md_exists(tmp_path)
        assert not result.passed
        assert "not found" in result.issues[0].lower()


class TestCheckDirectoryStructure:
    def test_passes_with_allowed_dirs_only(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill")
        (tmp_path / "references").mkdir()
        (tmp_path / "assets").mkdir()
        (tmp_path / "scripts").mkdir()
        result = check_directory_structure(tmp_path)
        assert result.passed

    def test_passes_with_no_subdirs(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill")
        result = check_directory_structure(tmp_path)
        assert result.passed

    def test_fails_with_unexpected_dirs(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill")
        (tmp_path / "utils").mkdir()
        (tmp_path / "lib").mkdir()
        result = check_directory_structure(tmp_path)
        assert not result.passed
        assert "Unexpected directories" in result.issues[0]
        assert "utils/" in result.issues[0]
        assert "lib/" in result.issues[0]

    def test_passes_with_nested_dirs_under_allowed(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill")
        (tmp_path / "references").mkdir()
        (tmp_path / "references" / "deep").mkdir()
        (tmp_path / "references" / "deep" / "nested.md").write_text("# Nested")
        result = check_directory_structure(tmp_path)
        assert result.passed

    def test_ignores_files_at_root(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill")
        (tmp_path / "extra.txt").write_text("extra")
        result = check_directory_structure(tmp_path)
        assert result.passed


class TestCheckOrphans:
    def test_passes_when_all_reachable(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/advanced.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": ["references/advanced.md"],
            "references/advanced.md": [],
        }
        result = check_orphans(md_files, link_graph)
        assert result.passed

    def test_fails_with_orphans(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused.md": [],
        }
        result = check_orphans(md_files, link_graph)
        assert not result.passed
        assert any("unused.md" in issue for issue in result.issues)

    def test_handles_circular_links(self) -> None:
        md_files = ["SKILL.md", "references/a.md", "references/b.md", "references/c.md"]
        link_graph = {
            "SKILL.md": ["references/a.md"],
            "references/a.md": ["references/b.md"],
            "references/b.md": ["references/c.md"],
            "references/c.md": ["references/a.md"],
        }
        result = check_orphans(md_files, link_graph)
        assert result.passed

    def test_handles_isolated_orphan_group(self) -> None:
        md_files = ["SKILL.md", "references/a.md", "references/b.md"]
        link_graph = {
            "SKILL.md": [],
            "references/a.md": ["references/b.md"],
            "references/b.md": ["references/a.md"],
        }
        result = check_orphans(md_files, link_graph)
        assert not result.passed
        assert any("a.md" in issue for issue in result.issues)
        assert any("b.md" in issue for issue in result.issues)


class TestCheckBrokenLinks:
    def test_passes_when_all_links_exist(self, tmp_path: Path) -> None:
        (tmp_path / "references").mkdir()
        (tmp_path / "references" / "guide.md").write_text("# Guide")
        all_links = {"SKILL.md": ["references/guide.md"]}
        result = check_broken_links(tmp_path, all_links)
        assert result.passed

    def test_fails_with_broken_links(self, tmp_path: Path) -> None:
        all_links = {"SKILL.md": ["references/missing.md"]}
        result = check_broken_links(tmp_path, all_links)
        assert not result.passed
        assert any("missing.md" in issue for issue in result.issues)

    def test_reports_multiple_broken_links(self, tmp_path: Path) -> None:
        (tmp_path / "references").mkdir()
        (tmp_path / "references" / "exists.md").write_text("# Exists")
        all_links = {"SKILL.md": ["references/exists.md", "references/missing1.md", "references/missing2.md"]}
        result = check_broken_links(tmp_path, all_links)
        assert not result.passed
        assert any("missing1.md" in issue for issue in result.issues)
        assert any("missing2.md" in issue for issue in result.issues)

    def test_handles_empty_links(self, tmp_path: Path) -> None:
        all_links: dict[str, list[str]] = {}
        result = check_broken_links(tmp_path, all_links)
        assert result.passed

    def test_passes_with_nested_file_to_nested_file(self, tmp_path: Path) -> None:
        (tmp_path / "references").mkdir()
        (tmp_path / "references" / "model_selection").mkdir()
        (tmp_path / "references" / "model_selection" / "assess.md").write_text("# Assess")
        all_links = {"references/model_selection.md": ["references/model_selection/assess.md"]}
        result = check_broken_links(tmp_path, all_links)
        assert result.passed


class TestCheckRootRelativeLinks:
    def test_passes_with_root_relative_links(self) -> None:
        all_links = {
            "SKILL.md": ["references/guide.md", "assets/image.png"],
            "references/guide.md": ["references/advanced.md", "scripts/run.sh"],
        }
        result = check_root_relative_links(all_links)
        assert result.passed

    def test_fails_with_relative_links(self) -> None:
        all_links = {"references/guide.md": ["setup.md"]}
        result = check_root_relative_links(all_links)
        assert not result.passed
        assert any("setup.md" in issue for issue in result.issues)

    def test_fails_with_dot_dot_links(self) -> None:
        all_links = {"references/nested/guide.md": ["../setup.md"]}
        result = check_root_relative_links(all_links)
        assert not result.passed

    def test_normalizes_dot_slash_before_check(self) -> None:
        all_links = {"SKILL.md": ["./references/guide.md"]}
        result = check_root_relative_links(all_links)
        assert result.passed

    def test_handles_empty_links(self) -> None:
        all_links: dict[str, list[str]] = {}
        result = check_root_relative_links(all_links)
        assert result.passed


class TestFixtures:
    @pytest.fixture
    def fixtures_dir(self) -> Path:
        return Path(__file__).parent / "fixtures"

    def test_valid_skill_fixture(self, fixtures_dir: Path) -> None:
        skill_path = fixtures_dir / "valid_skill"
        assert check_skill_md_exists(skill_path).passed
        assert check_directory_structure(skill_path).passed

    def test_missing_skill_md_fixture(self, fixtures_dir: Path) -> None:
        skill_path = fixtures_dir / "missing_skill_md"
        assert not check_skill_md_exists(skill_path).passed

    def test_bad_dirs_fixture(self, fixtures_dir: Path) -> None:
        skill_path = fixtures_dir / "bad_dirs"
        assert check_skill_md_exists(skill_path).passed
        assert not check_directory_structure(skill_path).passed


class TestNormalizePattern:
    def test_strips_dot_slash(self) -> None:
        assert _normalize_pattern("./references/foo/*") == "references/foo/*"

    def test_strips_leading_slash(self) -> None:
        assert _normalize_pattern("/references/foo/*") == "references/foo/*"

    def test_no_change_without_prefix(self) -> None:
        assert _normalize_pattern("references/foo/*") == "references/foo/*"

    def test_strips_both_prefixes(self) -> None:
        assert _normalize_pattern("/./references/foo/*") == "references/foo/*"


class TestCheckOrphansWithIgnorePatterns:
    def test_no_patterns_existing_behavior(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=None)
        assert not result.passed
        assert any("unused.md" in issue for issue in result.issues)

    def test_pattern_matches_all_orphans(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["references/unused.md"])
        assert result.passed

    def test_pattern_matches_some_orphans(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused1.md", "references/unused2.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused1.md": [],
            "references/unused2.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["references/unused1.md"])
        assert not result.passed
        assert not any("unused1.md" in issue for issue in result.issues)
        assert any("unused2.md" in issue for issue in result.issues)

    def test_pattern_matches_no_orphans(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["references/other.md"])
        assert not result.passed
        assert any("unused.md" in issue for issue in result.issues)

    def test_multiple_patterns(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused1.md", "references/unused2.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused1.md": [],
            "references/unused2.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["references/unused1.md", "references/unused2.md"])
        assert result.passed

    def test_pattern_normalization_dot_slash(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["./references/unused.md"])
        assert result.passed

    def test_pattern_normalization_leading_slash(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "references/unused.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "references/unused.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["/references/unused.md"])
        assert result.passed

    def test_ignored_file_still_traversed_as_stepping_stone(self) -> None:
        md_files = ["SKILL.md", "references/stepping_stone.md", "references/final.md"]
        link_graph = {
            "SKILL.md": ["references/stepping_stone.md"],
            "references/stepping_stone.md": ["references/final.md"],
            "references/final.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["references/stepping_stone.md"])
        assert result.passed

    def test_wildcard_pattern(self) -> None:
        md_files = ["SKILL.md", "references/guide.md", "legacy/old1.md", "legacy/old2.md"]
        link_graph = {
            "SKILL.md": ["references/guide.md"],
            "references/guide.md": [],
            "legacy/old1.md": [],
            "legacy/old2.md": [],
        }
        result = check_orphans(md_files, link_graph, ignore_patterns=["legacy/*"])
        assert result.passed
