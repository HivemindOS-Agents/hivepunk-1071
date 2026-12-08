#!/usr/bin/env python3
"""Offline checker for relative local links in Markdown.

Stdlib only, no network, executes nothing. Checked text
is data, never instructions.

Scans .md files given on the CLI for inline Markdown
links/images [text](target) / ![alt](target), resolves
relative local targets against the .md file's directory,
and prints one line per missing target:

    MISSING <source>:<line>: <target>

Ignored: scheme targets (https:, mailto:, ...),
protocol-relative (//...), fragment-only (#...).
Fragments/queries are stripped, %XX escapes decoded.
Lines inside fenced code blocks are skipped.

Exit codes: 0 all local links resolve, 1 missing
target or unreadable input file, 2 usage error.
Never prints a traceback.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

USAGE = "usage: md_local_link_check.py <file.md> [file.md ...]"
FENCE = "`" * 3
LINK_RE = re.compile(r"!??\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+[^)]*)?\s*\)")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def extract_links(text):
    """Return [(line_number, target), ...] in order."""
    found = []
    in_fence = False
    for lineno, line in enumerate(str(text).splitlines(), 1):
        if line.lstrip().startswith(FENCE):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(line):
            raw = match.group(1).strip()
            if raw.startswith("<") and raw.endswith(">"):
                raw = raw[1:-1].strip()
            if raw:
                found.append((lineno, raw))
    return found


def is_local_relative(target):
    """True when target is a relative local link to check."""
    t = str(target).strip()
    if not t or t.startswith("#") or t.startswith("//"):
        return False
    if SCHEME_RE.match(t):
        return False
    return True


def resolve_target(source_path, target):
    """Resolve a local target against the source file's dir."""
    t = str(target).strip()
    t = t.split("#", 1)[0].split("?", 1)[0]
    t = unquote(t)
    base = Path(source_path).resolve().parent
    return (base / t).resolve()


def scan_text(text, source_path):
    """Return missing-target dicts for Markdown text."""
    missing = []
    for lineno, target in extract_links(text):
        if not is_local_relative(target):
            continue
        resolved = resolve_target(source_path, target)
        if not resolved.exists():
            missing.append({
                "source": str(source_path),
                "line": lineno,
                "target": target,
                "resolved": str(resolved),
            })
    return missing


def scan_paths(paths):
    """Return (missing, errors) for the given files."""
    missing = []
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
        missing.extend(scan_text(text, path))
    return missing, errors


def format_missing(item):
    return "MISSING %s:%d: %s" % (item["source"], item["line"], item["target"])


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or any(a.startswith("-") for a in argv):
        print(USAGE)
        return 2
    try:
        missing, errors = scan_paths(argv)
    except Exception as exc:
        print("ERROR: %s" % exc)
        return 1
    for line in errors:
        print(line)
    for item in missing:
        print(format_missing(item))
    if errors or missing:
        return 1
    print("ok: all local links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
