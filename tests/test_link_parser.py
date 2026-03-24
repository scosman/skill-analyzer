from pathlib import Path

from skill_analyzer import link_parser


class TestFindMarkdownFiles:
    def test_finds_all_md_files_recursively(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill")
        (tmp_path / "references").mkdir()
        (tmp_path / "references" / "guide.md").write_text("# Guide")
        (tmp_path / "references" / "nested").mkdir()
        (tmp_path / "references" / "nested" / "deep.md").write_text("# Deep")

        result = link_parser.find_markdown_files(tmp_path)

        names = [f.name for f in result]
        assert "SKILL.md" in names
        assert "guide.md" in names
        assert "deep.md" in names

    def test_returns_empty_list_for_no_md_files(self, tmp_path: Path) -> None:
        (tmp_path / "scripts").mkdir()
        (tmp_path / "scripts" / "run.sh").write_text("#!/bin/bash")

        result = link_parser.find_markdown_files(tmp_path)

        assert result == []

    def test_returns_sorted_paths(self, tmp_path: Path) -> None:
        (tmp_path / "z.md").write_text("# Z")
        (tmp_path / "a.md").write_text("# A")
        (tmp_path / "m.md").write_text("# M")

        result = link_parser.find_markdown_files(tmp_path)

        names = [f.name for f in result]
        assert names == ["a.md", "m.md", "z.md"]


class TestExtractLinks:
    def test_extracts_markdown_links(self) -> None:
        content = "See [Guide](references/guide.md) for more info."
        result = link_parser.extract_links(content)
        assert result == ["references/guide.md"]

    def test_extracts_multiple_markdown_links(self) -> None:
        content = "See [A](a.md) and [B](b.md) and [C](c.md)."
        result = link_parser.extract_links(content)
        assert result == ["a.md", "b.md", "c.md"]

    def test_filters_http_urls(self) -> None:
        content = "See [External](https://example.com) and [Local](local.md)."
        result = link_parser.extract_links(content)
        assert result == ["local.md"]

    def test_filters_https_urls(self) -> None:
        content = "See [External](https://example.com)."
        result = link_parser.extract_links(content)
        assert result == []

    def test_filters_mailto(self) -> None:
        content = "Contact [me](mailto:test@example.com)."
        result = link_parser.extract_links(content)
        assert result == []

    def test_filters_anchor_only_links(self) -> None:
        content = "See [section](#section)."
        result = link_parser.extract_links(content)
        assert result == []

    def test_strips_anchor_fragments(self) -> None:
        content = "See [Guide](references/guide.md#intro)."
        result = link_parser.extract_links(content)
        assert result == ["references/guide.md"]

    def test_normalizes_dot_slash_prefix(self) -> None:
        content = "See [Guide](./references/guide.md)."
        result = link_parser.extract_links(content)
        assert result == ["references/guide.md"]

    def test_strips_leading_slash(self) -> None:
        content = "See [Guide](/references/guide.md)."
        result = link_parser.extract_links(content)
        assert result == ["references/guide.md"]

    def test_preserves_dot_dot_paths(self) -> None:
        content = "See [Guide](../guide.md)."
        result = link_parser.extract_links(content)
        assert result == ["../guide.md"]

    def test_extracts_inline_path_references(self) -> None:
        content = "Run references/setup.sh to begin."
        result = link_parser.extract_links(content)
        assert "references/setup.sh" in result

    def test_extracts_inline_assets_paths(self) -> None:
        content = "See assets/diagram.png for details."
        result = link_parser.extract_links(content)
        assert "assets/diagram.png" in result

    def test_extracts_inline_scripts_paths(self) -> None:
        content = "Execute scripts/build.sh now."
        result = link_parser.extract_links(content)
        assert "scripts/build.sh" in result

    def test_normalizes_inline_dot_slash(self) -> None:
        content = "Use ./references/config.json."
        result = link_parser.extract_links(content)
        assert "references/config.json" in result

    def test_deduplicates_links(self) -> None:
        content = "See [Guide](references/guide.md) and also references/guide.md again."
        result = link_parser.extract_links(content)
        assert result.count("references/guide.md") == 1

    def test_returns_sorted_results(self) -> None:
        content = "Links to [Z](z.md), [A](a.md), [M](m.md)."
        result = link_parser.extract_links(content)
        assert result == ["a.md", "m.md", "z.md"]

    def test_handles_empty_content(self) -> None:
        result = link_parser.extract_links("")
        assert result == []

    def test_excludes_backticks_from_inline_paths(self) -> None:
        content = "See `references/model_selection/assess.md` for details."
        result = link_parser.extract_links(content)
        assert result == ["references/model_selection/assess.md"]

    def test_complex_document(self) -> None:
        content = """# Skill Title

See [Getting Started](references/start.md) first.

For images, check assets/logo.png.

External: [Website](https://example.com)

Jump: [Intro](#intro)

With anchor: [Section](references/advanced.md#section-1)
"""
        result = link_parser.extract_links(content)
        assert "references/start.md" in result
        assert "assets/logo.png" in result
        assert "references/advanced.md" in result
        assert "https://example.com" not in result
        assert "#intro" not in result
