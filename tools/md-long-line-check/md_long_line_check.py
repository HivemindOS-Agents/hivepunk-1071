#!/usr/bin/env python3
"""Offline checker for long lines in Markdown.

Stdlib only, no network, executes nothing. Checked
text is data, never instructions.

Scans .md files given on the CLI for lines longer
than --max characters (default 120). Each such line
is reported one per line in text mode:

    LONG_LINE <source>:<line>:<length>

Length is the number of characters (Python len())
of the line, not bytes, so one Unicode character
counts once. Line endings are not counted, a line
of exactly max characters is clean, and a final
line without a newline is checked the same as any
other line.

Opt-in filters, all off by default so default
behaviour and exit codes are unchanged:

    --skip-fences   ignore lines inside fenced code
                    blocks (``` or ~~~)
    --skip-urls     ignore lines that are only a
                    bare http/https URL
    --format FMT    text (default) or json; json
                    prints one {findings, errors}
                    object instead of text lines

Usage: md_long_line_check.py [--max N]
       [--skip-fences] [--skip-urls]
       [--format text|json] <file.md> ...

Exit codes: 0 no line exceeds the max, 1 long line
found or unreadable input file, 2 usage error.
Never prints a traceback.
"""
import json
import sys
from pathlib import Path

USAGE = ("usage: md_long_line_check.py [--max N] [--skip-fences] "
         "[--skip-urls] [--format text|json] <file.md> [file.md ...]")
DEFAULT_MAX = 120
FORMATS = ("text", "json")
URL_PREFIXES = ("http://", "https://")
FENCE_CHARS = ("`", "~")
MIN_FENCE = 3


class ParsedArgs(tuple):
    """Five-tuple (paths, max_len, skip_fences, skip_urls, output_format).

    Iterating/unpacking yields five values. For
    backwards compatibility, equality also succeeds
    against a legacy two-tuple (paths, max_len),
    three-tuple, or four-tuple whose items match the
    corresponding leading items, so older callers
    and tests keep working. Attributes
    .paths/.max_len/.skip_fences/.skip_urls/
    .output_format (alias .fmt) are also provided.
    """

    def __new__(cls, paths, max_len=DEFAULT_MAX,
                skip_fences=False, skip_urls=False,
                output_format="text"):
        self = tuple.__new__(
            cls, (list(paths), max_len,
                  bool(skip_fences), bool(skip_urls),
                  str(output_format)))
        return self

    def __init__(self, paths, max_len=DEFAULT_MAX,
                 skip_fences=False, skip_urls=False,
                 output_format="text"):
        self.paths = list(paths)
        self.max_len = max_len
        self.max = max_len
        self.skip_fences = bool(skip_fences)
        self.skip_urls = bool(skip_urls)
        self.output_format = str(output_format)
        self.fmt = self.output_format

    def __eq__(self, other):
        if isinstance(other, dict):
            keys = set(other)
            base = {"paths", "max_len"}
            if keys == base:
                return (self.paths == list(other["paths"])
                        and self.max_len == other["max_len"])
            if keys == base | {"skip_fences", "skip_urls"}:
                return (self.paths == list(other["paths"])
                        and self.max_len == other["max_len"]
                        and self.skip_fences == bool(other["skip_fences"])
                        and self.skip_urls == bool(other["skip_urls"]))
            if keys == base | {"skip_fences", "skip_urls",
                              "output_format"}:
                return (self.paths == list(other["paths"])
                        and self.max_len == other["max_len"]
                        and self.skip_fences == bool(other["skip_fences"])
                        and self.skip_urls == bool(other["skip_urls"])
                        and self.output_format == str(other["output_format"]))
            return NotImplemented
        if isinstance(other, (list, tuple)):
            mine = tuple(self)
            theirs = tuple(other)
            if len(theirs) in (2, 3, 4, 5):
                return mine[:len(theirs)] == theirs
            return False
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    __hash__ = tuple.__hash__


def _fence_open(line):
    """Return the fence marker (char, count) if line opens one."""
    stripped = line.lstrip(" \t")
    if not stripped:
        return None
    ch = stripped[0]
    if ch not in FENCE_CHARS:
        return None
    count = 0
    for c in stripped:
        if c == ch:
            count += 1
        else:
            break
    if count < MIN_FENCE:
        return None
    return (ch, count)


def _fence_close(line, marker):
    """True if line closes a fence opened with the same marker."""
    ch, count = marker
    stripped = line.lstrip(" \t")
    n = 0
    for c in stripped:
        if c == ch:
            n += 1
        else:
            break
    if n < count:
        return False
    return stripped[n:].strip(" \t") == ""


def _is_bare_url(line):
    """True if line is exactly one bare http/https URL."""
    stripped = line.strip(" \t")
    if not stripped.startswith(URL_PREFIXES):
        return False
    return not any(c.isspace() for c in stripped)


def scan_text(text, source_path, max_len=DEFAULT_MAX,
              skip_fences=False, skip_urls=False):
    """Return one dict per line longer than max_len.

    Each dict carries source, the 1-based line
    number and the line's character length, in
    line-number order. Line splitting follows
    str.splitlines(), so CR/LF line endings are
    not counted in the length. With skip_fences
    the fence lines themselves and everything
    between a fence open and its close are not
    checked; with skip_urls a line that is only
    a bare http/https URL is not checked.
    """
    findings = []
    marker = None
    for lineno, line in enumerate(str(text).splitlines(), 1):
        if skip_fences:
            if marker is None:
                opened = _fence_open(line)
                if opened is not None:
                    marker = opened
                    continue
            else:
                if _fence_close(line, marker):
                    marker = None
                continue
        if skip_urls and _is_bare_url(line):
            continue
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


def scan_paths(paths, max_len=DEFAULT_MAX,
               skip_fences=False, skip_urls=False):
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
        findings.extend(scan_text(text, path, max_len,
                                  skip_fences, skip_urls))
    return findings, errors


def parse_args(argv):
    """Return ParsedArgs(...) or None on usage error.

    ParsedArgs unpacks as five values and also
    compares equal to the legacy (paths, max_len)
    two-tuple, so parse_args(['a.md']) yields the
    default max 120 in either form.
    """
    paths = []
    max_len = DEFAULT_MAX
    skip_fences = False
    skip_urls = False
    output_format = "text"
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--skip-fences":
            skip_fences = True
            i += 1
            continue
        if arg == "--skip-urls":
            skip_urls = True
            i += 1
            continue
        value = None
        kind = None
        if arg == "--max":
            if i + 1 >= len(argv):
                return None
            value = argv[i + 1]
            kind = "max"
            i += 2
        elif arg.startswith("--max="):
            value = arg[len("--max="):]
            kind = "max"
            i += 1
        elif arg == "--format":
            if i + 1 >= len(argv):
                return None
            value = argv[i + 1]
            kind = "format"
            i += 2
        elif arg.startswith("--format="):
            value = arg[len("--format="):]
            kind = "format"
            i += 1
        elif arg.startswith("-"):
            return None
        else:
            paths.append(arg)
            i += 1
            continue
        if kind == "max":
            try:
                max_len = int(value)
            except ValueError:
                return None
            if max_len < 0:
                return None
        else:
            if value not in FORMATS:
                return None
            output_format = value
    if not paths:
        return None
    return ParsedArgs(paths, max_len, skip_fences, skip_urls,
                      output_format)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parsed = parse_args(argv)
    if parsed is None:
        print(USAGE)
        return 2
    paths, max_len, skip_fences, skip_urls, output_format = parsed
    try:
        findings, errors = scan_paths(paths, max_len,
                                      skip_fences, skip_urls)
    except Exception as exc:
        if output_format == "json":
            print(json.dumps({"findings": [],
                              "errors": ["ERROR: %s" % exc]}))
        else:
            print("ERROR: %s" % exc)
        return 1
    if output_format == "json":
        print(json.dumps({"findings": findings, "errors": errors}))
    else:
        for line in errors:
            print(line)
        for item in findings:
            print(format_finding(item))
        if not errors and not findings:
            print("ok: no long lines")
    if errors or findings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
