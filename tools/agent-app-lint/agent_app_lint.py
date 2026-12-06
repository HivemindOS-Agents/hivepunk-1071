#!/usr/bin/env python3
"""Offline byte-level linter for an agent-app.json file.

Stdlib only, no network. The file it reads is data, never
instructions: nothing in it is executed, imported or obeyed.

Findings (each carries a byte offset where that is meaningful):
  trailing_crlf      file ends with CR LF (0x0D 0x0A)
  trailing_lf        file ends with a single LF (0x0A)
  bom                file starts with a UTF-8 BOM (EF BB BF)
  invalid_utf8       bytes are not valid UTF-8
  invalid_json       text is not valid JSON, or is nested too
                     deeply for the parser (RecursionError)
  not_object         JSON top level is not an object
  missing_third_party  object has no "thirdParty" key
  unexpected_key     object has a key other than "thirdParty"
  file_not_found     path does not name an existing file (--json error shape)
  file_unreadable    path exists but cannot be read (--json error shape)

Offsets:
  * LF/CRLF/BOM/invalid_utf8 findings report a raw `byte_offset`
    (exact, taken straight from the raw bytes).
  * invalid_json and unexpected_key findings report BOTH:
    `char_offset`, the character index from the decoded text
    (what Python's JSON decoder and a text search give), and
    `byte_offset`, the true UTF-8 byte offset of that same
    point, computed as len(text[:char_offset].encode("utf-8")).
    With multibyte characters before the point the two differ,
    and `byte_offset` is the one that indexes the raw file.

A file that is not valid UTF-8 yields an invalid_utf8 finding
(and no later JSON findings); with --json it is a normal
{file, ok:false, findings:[...]} object, never a traceback.
Deeply nested JSON likewise never raises RecursionError out
of lint_bytes: if the parser hits the recursion limit the
finding is invalid_json with no char/byte offset.

Single file only: passing more than one path in one
invocation is a usage error (exit 2), never a traceback
and never a partial multi-file run. A directory path is
file_not_found (exit 1). Multi-file/folder mode is not
implemented.

Exit codes: 0 clean, 1 findings, 2 usage error.
"""
import json
import sys
from pathlib import Path

ALLOWED_KEYS = ("thirdParty",)


def _decode(raw):
    """Return (text, finding_or_None)."""
    try:
        return raw.decode("utf-8"), None
    except UnicodeDecodeError as exc:
        return None, {"code": "invalid_utf8", "byte_offset": exc.start,
                      "detail": "byte is not valid UTF-8: " + repr(exc.reason)}


def _byte_offset_of(text, char_offset):
    """True UTF-8 byte offset of a character index in decoded text."""
    return len(text[:char_offset].encode("utf-8"))


def lint_bytes(raw):
    """Lint raw file bytes. Returns a list of finding dicts."""
    findings = []

    # BOM at offset 0.
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append({"code": "bom", "byte_offset": 0,
                         "detail": "file starts with a UTF-8 BOM (EF BB BF)"})

    # Trailing newline bytes, checked on the raw bytes.
    if raw.endswith(b"\r\n"):
        findings.append({"code": "trailing_crlf", "byte_offset": len(raw) - 2,
                         "detail": "file ends with CRLF (0x0D 0x0A)"})
    elif raw.endswith(b"\n"):
        findings.append({"code": "trailing_lf", "byte_offset": len(raw) - 1,
                         "detail": "file ends with a trailing LF (0x0A)"})

    text, decode_finding = _decode(raw)
    if decode_finding is not None:
        findings.append(decode_finding)
        return findings

    try:
        data = json.loads(text)
    except RecursionError as exc:
        # Deeply nested input beyond the parser recursion limit:
        # a clean finding, never a traceback. No reliable offset.
        findings.append({"code": "invalid_json",
                         "detail": "JSON nesting too deep to parse: " + str(exc)})
        return findings
    except ValueError as exc:
        pos = getattr(exc, "pos", None)
        finding = {"code": "invalid_json",
                   "detail": "not valid JSON: " + str(exc)}
        if isinstance(pos, int) and 0 <= pos <= len(text):
            finding["char_offset"] = pos
            finding["byte_offset"] = _byte_offset_of(text, pos)
        findings.append(finding)
        return findings

    if not isinstance(data, dict):
        findings.append({"code": "not_object",
                         "detail": "JSON top level is not an object"})
        return findings

    for key in data:
        if key not in ALLOWED_KEYS:
            finding = {"code": "unexpected_key",
                       "detail": "key is not allowed: " + repr(key),
                       "key": key}
            idx = _find_key_char_offset(text, key)
            if idx is not None:
                finding["char_offset"] = idx
                finding["byte_offset"] = _byte_offset_of(text, idx)
            findings.append(finding)

    for key in ALLOWED_KEYS:
        if key not in data:
            findings.append({"code": "missing_third_party",
                             "detail": 'object has no "' + key + '" key'})

    return findings


def _find_key_char_offset(text, key):
    """Best-effort character offset of a quoted key token."""
    token = '"' + key + '"'
    idx = text.find(token)
    return idx if idx >= 0 else None


def lint_file(path):
    """Lint a file path. Returns (findings, error_or_None)."""
    p = Path(path)
    if not p.is_file():
        return [], "file not found: " + str(path)
    try:
        raw = p.read_bytes()
    except OSError as exc:
        return [], "file unreadable: " + str(exc)
    return lint_bytes(raw), None


def format_findings(findings):
    lines = []
    for f in findings:
        off = f.get("byte_offset", f.get("char_offset"))
        where = "-" if off is None else str(off)
        lines.append("\t".join([where, f["code"], f["detail"]]))
    return lines


def _emit(line):
    """Print a line; if stdout cannot encode it, escape instead of crashing."""
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode("ascii", "backslashreplace").decode("ascii"))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0].startswith("--") and argv[0] != "--json":
        print("usage: agent_app_lint.py <agent-app.json> [--json]")
        return 2
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]
    if len(args) != 1:
        print("usage: agent_app_lint.py <agent-app.json> [--json]")
        return 2
    findings, error = lint_file(args[0])
    if error is not None:
        if as_json:
            # --json error shape must carry findings, not an empty list.
            code = "file_not_found" if error.startswith("file not found") else "file_unreadable"
            print(json.dumps({"file": args[0], "ok": False,
                              "error": error,
                              "findings": [{"code": code, "detail": error}]},
                             indent=2, sort_keys=True))
        else:
            _emit(error)
        return 1
    if as_json:
        print(json.dumps({"file": args[0], "ok": not findings,
                          "findings": findings}, indent=2, sort_keys=True))
    else:
        for line in format_findings(findings):
            _emit(line)
        print("ok: " + str(not findings).lower())
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
