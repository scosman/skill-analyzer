import argparse
import sys
from pathlib import Path

from .analyzer import analyze


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="analyze_skill",
        description="Validate Agent Skills directories against the Agent Skills specification",
    )
    parser.add_argument("path", nargs="?", help="Path to skill directory")
    parser.add_argument(
        "--ignore-orphan-path",
        action="append",
        default=[],
        metavar="PATTERN",
        help="Glob pattern for markdown paths to exclude from orphan detection (repeatable)",
    )
    args = parser.parse_args()

    if args.path is None:
        print("usage: analyze_skill <PATH>", file=sys.stderr)
        sys.exit(2)

    skill_path = Path(args.path)

    if not skill_path.exists():
        print(f"Error: path does not exist: {skill_path}", file=sys.stderr)
        sys.exit(2)

    if not skill_path.is_dir():
        print(f"Error: path is not a directory: {skill_path}", file=sys.stderr)
        sys.exit(2)

    try:
        result = analyze(skill_path, ignore_orphan_patterns=args.ignore_orphan_path)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)

    for check in result.results:
        print(f"Checking: {check.name}")
        if check.passed:
            symbol = "✓"
            if check.name == "SKILL.md exists":
                print(f"  {symbol} SKILL.md found")
            elif check.name == "Directory structure":
                print(f"  {symbol} No unexpected directories")
            elif check.name == "Orphan detection":
                print(f"  {symbol} All markdown files reachable from SKILL.md")
            elif check.name == "Link targets exist":
                print(f"  {symbol} All links resolve")
            elif check.name == "Links are root-relative":
                print(f"  {symbol} All links use root-relative paths")
            else:
                print(f"  {symbol} Passed")
        else:
            print("  ✗ " + check.issues[0])
            for issue in check.issues[1:]:
                print(f"    {issue}")

    print()
    print("─" * 25)
    total = len(result.results)
    if result.passed:
        print(f"Result: All {total} checks passed ✓")
        sys.exit(0)
    else:
        print(f"Result: {result.failed_count} of {total} checks failed ✗")
        sys.exit(1)


if __name__ == "__main__":
    main()
