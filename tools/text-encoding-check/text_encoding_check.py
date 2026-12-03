#!/usr/bin/env python3
"""Offline text-encoding checker.

Checks a text file for:
  - invalid_utf8: bytes that are not valid UTF-8,
  - utf8_bom: a UTF-8 byte-order mark (EF BB BF)
    at the start of the file,
  - mixed_line_endings: both CRLF and bare LF line
    endings in the same file (a file using only one
    style is clean),
  - trailing_whitespace: a space or tab at the end
    of a line (reported per line).

No network, read-only. Exit: 0 = clean,
1 = findings found or unreadable input (missing
file, directory), 2 = usage error.

Usage: python3 text_encoding_check.py PATH [--json]
"""
import json
import re
import sys
from pathlib import Path

BOM = b"\xef\xbb\xbf"
ENDING = re.compile(r"\r\n|\n|\r")


def _mixed_finding(text, source):
    """One finding at the first line using the second style."""
    seen = set()
    for m in ENDING.finditer(text):
        token = m.group(0)
        style = "CRLF" if token == "\r\n" else "LF" if token == "\n" else None
        if style is None:
            continue
        if style not in seen:
            if seen:
                line = text[:m.start()].count("\n") + 1
                return {"line": line, "type": "mixed_line_endings",
                        "detail": "file mixes CRLF and LF line endings (second style %s first appears here)" % style}
            seen.add(style)
    return None


def _line_findings(text):
    findings = []
    mixed = _mixed_finding(text, "")
    if mixed is not None:
        findings.append(mixed)
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.endswith((" ", "\t")):
            findings.append({"line": lineno, "type": "trailing_whitespace",
                             "detail": "line ends with trailing whitespace: %r" % line[-20:]})
    findings.sort(key=lambda f: (f["line"], f["type"]))
    return findings


def check_text(text, source="text"):
    """Check decoded text for mixed endings/trailing space.

    Returns {'ok','file','findings','finding_count'}.
    Raises ValueError on bad input types.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    findings = _line_findings(text)
    return {"ok": not findings, "file": source,
            "findings": findings, "finding_count": len(findings)}


def check_bytes(data, source="bytes"):
    """Check raw bytes: BOM, UTF-8 validity, line checks.

    Returns the same shape as check_text. Invalid
    UTF-8 is a finding (invalid_utf8); line checks
    are then skipped because text lines cannot be
    decoded reliably. Raises ValueError on bad types.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError("data must be bytes")
    raw = bytes(data)
    findings = []
    body = raw
    if raw.startswith(BOM):
        findings.append({"line": 1, "type": "utf8_bom",
                         "detail": "file starts with a UTF-8 byte-order mark (EF BB BF)"})
        body = raw[len(BOM):]
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as exc:
        line = body[:exc.start].count(b"\n") + 1
        findings.append({"line": line, "type": "invalid_utf8",
                         "detail": "invalid UTF-8 at byte %d: %s" % (exc.start, exc.reason)})
        findings.sort(key=lambda f: (f["line"], f["type"]))
        return {"ok": False, "file": source,
                "findings": findings, "finding_count": len(findings)}
    findings.extend(_line_findings(text))
    findings.sort(key=lambda f: (f["line"], f["type"]))
    return {"ok": not findings, "file": source,
            "findings": findings, "finding_count": len(findings)}


def check_file(path):
    """Read and check a file; adds 'error' (OSError only)."""
    p = Path(path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        detail = "%s: %s" % (type(exc).__name__, exc)
        return {"file": str(path), "error": detail, "ok": False,
                "findings": [{"line": None, "type": "unreadable", "detail": detail}],
                "finding_count": 1}
    result = check_bytes(data, source=str(path))
    result["error"] = None
    return result


def format_result(result):
    if result.get("error"):
        return "%s: error: unreadable: %s" % (result["file"], result["error"])
    if result["ok"]:
        return "%s: ok: no findings" % result["file"]
    lines = []
    for f in result["findings"]:
        where = "%s:%s" % (result["file"], f["line"]) if f["line"] is not None else result["file"]
        lines.append("%s: %s: %s" % (where, f["type"], f["detail"]))
    lines.append("%s: %d finding(s)" % (result["file"], result["finding_count"]))
    return "\n".join(lines)


USAGE = "usage: python3 text_encoding_check.py PATH [--json]"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths, as_json = [], False
    for a in args:
        if a == "--json":
            as_json = True
        elif not a.startswith("-"):
            paths.append(a)
        else:
            print(USAGE)
            return 2
    if len(paths) != 1:
        print(USAGE)
        return 2
    result = check_file(paths[0])
    print(json.dumps(result, indent=2, sort_keys=True) if as_json else format_result(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
