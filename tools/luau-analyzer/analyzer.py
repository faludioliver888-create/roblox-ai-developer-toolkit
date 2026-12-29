"""
Roblox Luau Code Analyzer
Static analyzer for common Roblox Luau mistakes.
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
        r"\bwhile\s+true\s+do\b",
        "Check that this loop yields or has a safe exit condition.",
    ),
]


def mask_comments_and_strings(source):
    result = list(source)
    i = 0
    length = len(source)

    def mask(start, end):
        for pos in range(start, end):
            if source[pos] != "\n":
                result[pos] = " "

    while i < length:

        # Line or long comments
        if source.startswith("--", i):
            long_match = re.match(r"--\[(=*)\[", source[i:])

            if long_match:
                equals = long_match.group(1)
                closing = "]" + equals + "]"
                start = i
                content_start = i + len(long_match.group(0))
                end_pos = source.find(closing, content_start)

                if end_pos == -1:
                    i = length
                else:
                    i = end_pos + len(closing)

                mask(start, i)
                continue

            end_pos = source.find("\n", i)

            if end_pos == -1:
                end_pos = length

            mask(i, end_pos)
            i = end_pos
            continue

        # Quoted strings
        if source[i] in ('"', "'"):
            quote = source[i]
            start = i
            i += 1

            while i < length:
                if source[i] == "\\":
                    i += 2
                    continue

                if source[i] == quote:
                    i += 1
                    break

                i += 1

            mask(start, min(i, length))
            continue

        # Long strings
        if source[i] == "[":
            long_match = re.match(r"\[(=*)\[", source[i:])

            if long_match:
                equals = long_match.group(1)
                closing = "]" + equals + "]"
                start = i
                content_start = i + len(long_match.group(0))
                end_pos = source.find(closing, content_start)

                if end_pos == -1:
                    i = length
                else:
                    i = end_pos + len(closing)

                mask(start, i)
                continue

        i += 1

    return "".join(result)


def analyze(source):
    findings = []

    clean_source = mask_comments_and_strings(source)

    for line_number, line in enumerate(
        clean_source.splitlines(), start=1
    ):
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

    parser.add_argument(
        "file",
        help="Path to a Luau script"
    )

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
