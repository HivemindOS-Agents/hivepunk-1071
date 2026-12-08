#!/usr/bin/env python3
"""Offline checker for long lines in Markdown.

Stdlib only, no network, executes nothing. Checked
text is data, never instructions.

Scans .md files given on the CLI for lines longer
than --max characters (default 120). Each such line
is reported one per line:

    LONG_LINE <source>:<line>:<length>

Length is the number of characters (Python len())
of the line, not bytes, so one Unicode character
counts once. Line endings are not counted, a line
of exactly max characters is clean, and a final
line without a newline is checked the same as any
other line. Lines inside fenced code blocks or
blockquotes are checked the same as any other line.

Usage: md_long_line_check.py [--max N] <file.md> ...

Exit codes: 0 no line exceeds the max, 1 long line
found or unreadable input file, 2 usage error.
Never prints a traceback.
"""
import sys
from pathlib import Path

USAGE = "usage: md_long_line_check.py [--max N] <file.md> [file.md ...]"
DEFAULT_MAX = 120


def scan_text(text, source_path, max_len=DEFAULT_MAX):
    """Return one dict per line longer than max_len.

    Each dict carries source, the 1-based line
    number and the line's character length, in
    line-number order. Line splitting follows
    str.splitlines(), so CR/LF line endings are
    not counted in the length.
    """
    findings = []
    for lineno, line in enumerate(str(text).splitlines(), 1):
        length = len(line)
        if length > max_len:
            findings.append({
                "source": str(source_path),
                "line": lineno,
                "length": length,
            })
    return findings


def format_finding(item):
    return "LONG_LINE %s:%d:%d" % (
        item["source"], item["line"], item["length"])


def scan_paths(paths, max_len=DEFAULT_MAX):
    """Return (findings, errors) for the given files."""
    findings = []
    errors = []
    for path in paths:
        p = Path(path)
        if not p.is_file():
            errors.append("ERROR %s: file not found" % path)
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append("ERROR %s: file unreadable: %s" % (path, exc))
            continue
        findings.extend(scan_text(text, path, max_len))
    return findings, errors


def parse_args(argv):
    """Return (paths, max_len), or None on usage error."""
    paths = []
    max_len = DEFAULT_MAX
    i = 0
    while i < len(argv):
        arg = argv[i]
        value = None
        if arg == "--max":
            if i + 1 >= len(argv):
                return None
            value = argv[i + 1]
            i += 2
        elif arg.startswith("--max="):
            value = arg[len("--max="):]
            i += 1
        elif arg.startswith("-"):
            return None
        else:
            paths.append(arg)
            i += 1
            continue
        try:
            max_len = int(value)
        except ValueError:
            return None
        if max_len < 0:
            return None
    if not paths:
        return None
    return paths, max_len


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = parse_args(argv)
    if parsed is None:
        print(USAGE)
        return 2
    paths, max_len = parsed
    try:
        findings, errors = scan_paths(paths, max_len)
    except Exception as exc:
        print("ERROR: %s" % exc)
        return 1
    for line in errors:
        print(line)
    for item in findings:
        print(format_finding(item))
    if errors or findings:
        return 1
    print("ok: no long lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
