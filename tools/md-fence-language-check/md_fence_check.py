#!/usr/bin/env python3
"""Offline checker for fenced code blocks without a language.

Stdlib only, no network, executes nothing. Checked text
is data, never instructions.

Scans .md files given on the CLI for fenced code blocks
(opening fence of 3+ backticks or 3+ tildes). An opening
fence with an empty or whitespace-only info string has no
language tag and is reported one per line:

    FENCE_NO_LANGUAGE <source>:<line>

An opening fence never closed by a matching fence
(same character, run of 3+) before end of file is
reported at its opening line:

    FENCE_UNCLOSED <source>:<line>

Closing fences are never reported; a fence run of the
other character inside a block does not close it. An
unterminated block runs to end of file.

Exit codes: 0 every fenced block has a language tag
and is closed, 1 untagged or unclosed opening fence
or unreadable input file, 2 usage error. Never
prints a traceback.
"""
import re
import sys
from pathlib import Path

USAGE = "usage: md_fence_check.py <file.md> [file.md ...]"
BACKTICK = "`"
TILDE = "~"
FENCE_RE = re.compile(r"^(`{3,}|~{3,})(.*)$")


def scan_text(text, source_path):
    """Return one dict per untagged opening fence, in order.

    Each dict carries source and the 1-based opening
    line. A fence line is one whose left-stripped text
    starts with 3+ backticks or 3+ tildes. A closing
    fence uses the same character as its opening;
    the other character's run inside a block is
    ignored. Unclosed fences are not reported here;
    see find_unclosed_fences().
    """
    findings = []
    in_fence = False
    fence_char = ""
    for lineno, line in enumerate(str(text).splitlines(), 1):
        stripped = line.lstrip()
        match = FENCE_RE.match(stripped)
        if not match:
            continue
        run, rest = match.group(1), match.group(2)
        if in_fence:
            if run[0] == fence_char:
                in_fence = False
                fence_char = ""
            continue
        in_fence = True
        fence_char = run[0]
        if not rest.strip():
            findings.append({
                "source": str(source_path),
                "line": lineno,
            })
    return findings


def find_unclosed_fences(text, source_path):
    """Return one dict if a fence is never closed, else [].

    Each dict carries source and the 1-based opening
    line of the unclosed fence. A closing fence uses
    the same character as its opening (run of 3+);
    the other character's run inside a block does
    not close it. At most one entry per text, since
    only the last open block can be unclosed.
    """
    in_fence = False
    fence_char = ""
    open_line = 0
    for lineno, line in enumerate(str(text).splitlines(), 1):
        stripped = line.lstrip()
        match = FENCE_RE.match(stripped)
        if not match:
            continue
        run = match.group(1)
        if in_fence:
            if run[0] == fence_char:
                in_fence = False
                fence_char = ""
                open_line = 0
            continue
        in_fence = True
        fence_char = run[0]
        open_line = lineno
    if in_fence:
        return [{"source": str(source_path), "line": open_line}]
    return []


def format_finding(item):
    return "FENCE_NO_LANGUAGE %s:%d" % (item["source"], item["line"])


def format_unclosed(item):
    return "FENCE_UNCLOSED %s:%d" % (item["source"], item["line"])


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


def scan_paths_full(paths):
    """Return (findings, unclosed, errors) for the files."""
    findings = []
    unclosed = []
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
        unclosed.extend(find_unclosed_fences(text, path))
    return findings, unclosed, errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or any(a.startswith("-") for a in argv):
        print(USAGE)
        return 2
    try:
        findings, unclosed, errors = scan_paths_full(argv)
    except Exception as exc:
        print("ERROR: %s" % exc)
        return 1
    for line in errors:
        print(line)
    for item in findings:
        print(format_finding(item))
    for item in unclosed:
        print(format_unclosed(item))
    if errors or findings or unclosed:
        return 1
    print("ok: all fenced code blocks have a language")
    return 0


if __name__ == "__main__":
    sys.exit(main())
