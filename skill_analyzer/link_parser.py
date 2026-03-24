import re
from pathlib import Path


def find_markdown_files(skill_path: Path) -> list[Path]:
    return sorted(skill_path.rglob("*.md"))


def extract_links(content: str) -> list[str]:
    links = set()

    md_link_pattern = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
    inline_pattern = re.compile(r"(?:\./)?(?:references|assets|scripts)/[^\s\)>\]\n`]+")

    for match in md_link_pattern.finditer(content):
        target = match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        if "#" in target:
            target = target.split("#")[0]
        if target.startswith("/"):
            target = target[1:]
        if target.startswith("./"):
            target = target[2:]
        if target:
            links.add(target)

    for match in inline_pattern.finditer(content):
        target = match.group(0)
        target = target.rstrip(".,;:!?")
        if target.startswith("/"):
            target = target[1:]
        if target.startswith("./"):
            target = target[2:]
        if "#" in target:
            target = target.split("#")[0]
        if target:
            links.add(target)

    return sorted(links)
