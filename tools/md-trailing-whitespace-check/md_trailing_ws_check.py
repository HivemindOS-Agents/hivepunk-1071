#!/usr/bin/env python3
"""Offline checker for trailing whitespace in Markdown.

Stdlib only, no network, executes nothing. Checked
text is data, never instructions.

Scans .md files given on the CLI for lines ending
with a space or a tab. Each such line is reported
one per line:

    TRAILING_WS <source>:<line>

A line consisting only of spaces/tabs is flagged;
an empty line is clean. Line endings themselves
are not flagged, and a final line without a
newline is checked the same as any other line.
Lines inside fenced code blocks or blockquotes
are checked the same as any other line, and
Markdown hard line breaks (two trailing spaces)
are not exempted.

Exit codes: 0 no line ends with a space or tab,
1 trailing whitespace found or unreadable input
file, 2 usage error. Never prints a traceback.
"""
import sys
from pathlib import Path

USAGE = "usage: md_trailing_ws_check.py <file.md> [file.md ...]"
TRAILING_CHARS = (" ", "\t")


def scan_text(text, source_path):
    """Return one dict per line ending with space/tab.

    Each dict carries source and the 1-based line
    number, in line-number order. Line splitting
    follows str.splitlines(), so CR/LF line
    endings are not themselves flagged.
    """
    findings = []
    for lineno, line in enumerate(str(text).splitlines(), 1):
        if line.endswith(TRAILING_CHARS):
            findings.append({
                "source": str(source_path),
                "line": lineno,
            })
    return findings


def format_finding(item):
    return "TRAILING_WS %s:%d" % (item["source"], item["line"])


def scan_paths(paths):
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
        findings.extend(scan_text(text, path))
    return findings, errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or any(a.startswith("-") for a in argv):
        print(USAGE)
        return 2
    try:
        findings, errors = scan_paths(argv)
    except Exception as exc:
        print("ERROR: %s" % exc)
        return 1
    for line in errors:
        print(line)
    for item in findings:
        print(format_finding(item))
    if errors or findings:
        return 1
    print("ok: no trailing whitespace")
    return 0


if __name__ == "__main__":
    sys.exit(main())
