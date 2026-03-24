import subprocess
import sys
from pathlib import Path

import pytest

CLI_MODULE = "skill_analyzer.cli"


class TestCliMain:
    @pytest.fixture
    def fixtures_dir(self) -> Path:
        return Path(__file__).parent / "fixtures"

    def run_cli(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", CLI_MODULE] + args,
            capture_output=True,
            text=True,
        )

    def test_cli_all_pass(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "valid_skill")])
        assert result.returncode == 0
        assert "All 5 checks passed" in result.stdout

    def test_cli_failures(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "orphaned_files")])
        assert result.returncode == 1
        assert "checks failed" in result.stdout

    def test_cli_missing_path(self) -> None:
        result = self.run_cli([])
        assert result.returncode == 2
        assert "usage:" in result.stderr.lower()

    def test_cli_nonexistent_path(self) -> None:
        result = self.run_cli(["/nonexistent/path/xyz"])
        assert result.returncode == 2
        assert "does not exist" in result.stderr

    def test_cli_path_is_file(self, tmp_path: Path) -> None:
        file_path = tmp_path / "test.md"
        file_path.write_text("# Test")
        result = self.run_cli([str(file_path)])
        assert result.returncode == 2
        assert "not a directory" in result.stderr

    def test_cli_output_format_pass(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "valid_skill")])
        assert "Checking: SKILL.md exists" in result.stdout
        assert "SKILL.md found" in result.stdout
        assert "Checking: Directory structure" in result.stdout
        assert "No unexpected directories" in result.stdout

    def test_cli_output_format_fail(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "bad_dirs")])
        assert "Checking: Directory structure" in result.stdout
        assert "Unexpected directories" in result.stdout
        assert "utils/" in result.stdout
        assert "lib/" in result.stdout

    def test_cli_broken_links(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "broken_links")])
        assert result.returncode == 1
        assert "Broken links" in result.stdout
        assert "missing.md" in result.stdout

    def test_cli_non_root_relative(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "non_root_relative_links")])
        assert result.returncode == 1
        assert "Non-root-relative" in result.stdout

    def test_cli_circular_links(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "circular_links")])
        assert result.returncode == 0
        assert "All 5 checks passed" in result.stdout

    def test_cli_missing_skill_md(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "missing_skill_md")])
        assert result.returncode == 1
        assert "SKILL.md not found" in result.stdout
        assert "2 checks failed" in result.stdout

    def test_cli_ignore_orphan_path_flag_not_provided(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "orphaned_files")])
        assert result.returncode == 1
        assert "unused.md" in result.stdout

    def test_cli_ignore_orphan_path_single_flag(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "orphaned_files"), "--ignore-orphan-path", "references/unused.md"])
        assert result.returncode == 0
        assert "unused.md" not in result.stdout
        assert "All 5 checks passed" in result.stdout

    def test_cli_ignore_orphan_path_multiple_flags(self, fixtures_dir: Path) -> None:
        skill_path = fixtures_dir / "orphaned_files_multiple"
        result = self.run_cli(
            [
                str(skill_path),
                "--ignore-orphan-path",
                "references/unused1.md",
                "--ignore-orphan-path",
                "references/unused2.md",
            ]
        )
        assert result.returncode == 0
        assert "unused1.md" not in result.stdout
        assert "unused2.md" not in result.stdout
        assert "All 5 checks passed" in result.stdout

    def test_cli_ignore_orphan_path_no_matching_files(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "orphaned_files"), "--ignore-orphan-path", "nonexistent/*"])
        assert result.returncode == 1
        assert "unused.md" in result.stdout

    def test_cli_ignore_orphan_path_wildcard(self, fixtures_dir: Path) -> None:
        result = self.run_cli([str(fixtures_dir / "orphaned_files"), "--ignore-orphan-path", "references/unused*"])
        assert result.returncode == 0
        assert "All 5 checks passed" in result.stdout
