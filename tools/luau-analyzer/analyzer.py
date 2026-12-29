"""
Roblox Luau Code Analyzer
A lightweight static analyzer for common Luau mistakes.
"""

import argparse
import re
import sys
from pathlib import Path


RULES = [
    (
        "LUA001",
        "Use task.wait instead of wait",
        r"(?<![\w.])wait\s*\(",
        "Consider replacing wait() with task.wait().",
    ),
    (
        "LUA002",
        "Use task.spawn instead of spawn",
        r"(?<![\w.])spawn\s*\(",
        "Consider replacing spawn() with task.spawn().",
    ),
    (
        "LUA003",
        "Use task.delay instead of delay",
        r"(?<![\w.])delay\s*\(",
        "Consider replacing delay() with task.delay().",
    ),
    (
        "LUA004",
        "Possible deprecated global",
        r"\bgetfenv\s*\(",
        "Review whether getfenv() is necessary.",
    ),
    (
        "LUA005",
        "Potential busy loop",
        r"while\s+true\s+do",
        "Check that this loop yields or has a safe exit condition.",
    ),
]


def analyze(source):
    findings = []

    for line_number, line in enumerate(source.splitlines(), start=1):
        for rule_id, title, pattern, message in RULES:
            if re.search(pattern, line):
                findings.append({
                    "line": line_number,
                    "id": rule_id,
                    "title": title,
                    "message": message,
                })

    return findings


def main():
    parser = argparse.ArgumentParser(
        description="Analyze Roblox Luau scripts."
    )

    parser.add_argument("file", help="Path to a Luau script")

    args = parser.parse_args()
    path = Path(args.file)

    if not path.is_file():
        print(f"Error: File not found: {path}")
        return 2

    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"Error reading file: {error}")
        return 2

    findings = analyze(source)

    print("\nRoblox Luau Code Analyzer")
    print("=" * 40)

    if not findings:
        print("No configured issues found.")
        return 0

    for finding in findings:
        print(
            f"[{finding['id']}] Line {finding['line']}: "
            f"{finding['title']}"
        )
        print(f"  {finding['message']}\n")

    print(f"Total findings: {len(findings)}")

    return 1


if __name__ == "__main__":
    sys.exit(main())
